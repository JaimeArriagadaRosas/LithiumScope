"""Train and save a reduced-domain M1 locally; no acquisition or activation."""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from time import monotonic
from uuid import uuid4
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold, KFold

from lithiumscope.core.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.datasets.management.sources.local import local_training_source
from lithiumscope.model_1.preparation.training_data import prepare_training_data
from lithiumscope.model_1.training.factory import build_pipeline
from lithiumscope.model_1.training.preprocessing.tabular import OXIDES, TRACE_ELEMENTS
from lithiumscope.model_1.validation.identity_grouping import group_reported_names, merge_constraints
from lithiumscope.model_1.schema import applicability_profile
from lithiumscope.model_1.diagnostics.domain import fit_domain_profile
from lithiumscope.model_1.prediction.predictor import predict_model_1_frame
from lithiumscope.persistence.model_deserialization import load_model_artifact
from lithiumscope.resources.detection.device import DeviceInfo
from lithiumscope.resources.allocation.runtime import native_thread_limits
from lithiumscope.results.atomic_exports import write_json, write_table

SEED = 42
THREADS = min(4, os.cpu_count() or 1)
DEVICE = DeviceInfo("cpu", "CPU", THREADS, False, False, False)
# Initial reported OASIS range, not its unavailable final post-trim range.
# Fixed before fitting; test eligibility does not depend on predictions.
DOMAIN = (3.361, 100.574)
POLICIES = (("compact_2000", 2000, False), ("compact_1500", 1500, True),
            ("compact_1000", 1000, True), ("compact_800", 800, True))
MODELS = (
    ("random_forest", {"n_estimators": 350, "min_samples_leaf": 1, "max_features": 1.0, "n_jobs": THREADS}),
    ("random_forest", {"n_estimators": 350, "min_samples_leaf": 2, "max_features": 0.65, "n_jobs": THREADS}),
    ("hist_gradient_boosting", {"max_iter": 350, "learning_rate": .06, "max_leaf_nodes": 31, "min_samples_leaf": 15, "l2_regularization": .1}),
    ("hist_gradient_boosting", {"max_iter": 500, "learning_rate": .035, "max_leaf_nodes": 15, "min_samples_leaf": 10, "l2_regularization": .5}),
)
CANDIDATES = tuple((policy, family, params) for policy in POLICIES for family, params in MODELS)


def population(y):
    return y.between(*DOMAIN, inclusive="both")


def metrics(actual, predicted):
    return {"rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
            "mae": float(mean_absolute_error(actual, predicted)),
            "r2": float(r2_score(actual, predicted)), "rows": len(actual)}


def grouped_rows(item):
    groups = group_reported_names(item.raw_frame, item.groups)
    raw = item.raw_frame.loc[groups.index]
    # Known deposit/batch constraints from B07; not every publication is a deposit.
    batch = raw.get("Sample_material_batch_id", pd.Series("", index=raw.index)).astype(str)
    source = raw.get("source_sample", pd.Series("", index=raw.index)).astype(str)
    links = []
    for code in ("30009", "25383", "7253"):
        mask = batch.str.contains(r"(?<!\d)" + code + r"(?!\d)", regex=True, na=False)
        if code == "30009":
            mask |= source.str.contains("2021-MAC", case=False, regex=False, na=False)
        ids = raw.index[mask]
        if len(ids):
            links.extend((ids[0], other) for other in ids[1:])
    return merge_constraints(groups, links)


def select_rows(item, groups, train, policy):
    """Return selected TRAIN IDs and a reason for every input TRAIN row."""
    name, cap, trim = policy
    x, y = item.x.loc[train], item.y.loc[train]
    raw = item.raw_frame.loc[train]
    reasons = pd.Series("retained", index=x.index, dtype=object)
    reasons.loc[~population(y)] = "outside_target_domain"
    chemistry = [c for c in OXIDES + TRACE_ELEMENTS if c in x]
    quality = x[chemistry].notna().sum(axis=1)
    reasons.loc[reasons.eq("retained") & quality.lt(8)] = "insufficient_chemistry"
    eligible = reasons.index[reasons.eq("retained")]
    # Only identical measured features, label, source and nonempty sample ID.
    identities = raw.get("source_sample", pd.Series("", index=raw.index)).fillna("").astype(str)
    fallback = raw.get("Sample", pd.Series("", index=raw.index)).fillna("").astype(str)
    identities = identities.where(identities.str.strip().ne(""), fallback)
    keys = x.loc[eligible].assign(_li=y.loc[eligible], _sample=identities.loc[eligible],
                                 _source=raw.loc[eligible, "source_dataset"])
    known = keys._source.notna() & keys._sample.str.strip().str.casefold().map(
        lambda value: value not in {"", "nan", "none", "unknown", "na", "n/a", "-"})
    duplicates = keys.loc[known].index[keys.loc[known].duplicated(keep="first")]
    reasons.loc[duplicates] = "confirmed_exact_duplicate"
    eligible = reasons.index[reasons.eq("retained")]
    if trim and len(eligible):
        low, high = y.loc[eligible].quantile([.025, .975])
        outside = eligible[~y.loc[eligible].between(low, high)]
        reasons.loc[outside] = "train_quantile_tail"
    eligible = reasons.index[reasons.eq("retained")]
    if cap is not None and len(eligible) > cap:
        # Round robin through geographic, lithological, source and target strata.
        # Prefer complete chemistry; deterministic randomized tie break.
        strata = pd.DataFrame({"group": groups.loc[eligible].astype(str),
            "source": raw.loc[eligible, "source_dataset"].fillna("unknown").astype(str),
            "rock": x.loc[eligible, "Rock_type"].fillna("unknown").astype(str),
            "band": pd.cut(y.loc[eligible], [0, 5, 10, 20, 40, 60, 101],
                           include_lowest=True).astype(str),
            "quality": quality.loc[eligible],
            "tie": np.random.default_rng(SEED).random(len(eligible))}, index=eligible)
        strata = strata.sort_values(["quality", "tie"], ascending=[False, True])
        strata["rank"] = strata.groupby(["group", "source", "rock", "band"], sort=False).cumcount()
        keep = strata.sort_values(["rank", "quality", "tie"], ascending=[True, False, True]).head(cap).index
        reasons.loc[eligible.difference(keep)] = "redundancy_cap"
    keep = reasons.index[reasons.eq("retained")]
    if len(keep) < 50 or y.loc[keep].nunique() < 2:
        raise ValueError(f"Insufficient eligible training rows: {name}, {len(keep)}")
    return keep, reasons


def fit_predict(item, groups, train, test, candidate):
    policy, family, params = candidate
    keep, reasons = select_rows(item, groups, train, policy)
    if not keep.intersection(test).empty:
        raise ValueError("TRAIN/TEST overlap")
    model = build_pipeline(family, DEVICE, SEED, item.schema, params, final_fit=True)
    model.fit(item.x.loc[keep], item.y.loc[keep])
    pred = np.asarray(model.predict(item.x.loc[test]), float)
    if not np.isfinite(pred).all():
        raise ValueError("Nonfinite M1 predictions")
    return pred, model, keep, reasons


def splits(ids, groups=None, folds=5):
    if groups is None:
        iterator = KFold(folds, shuffle=True, random_state=SEED).split(ids)
    else:
        iterator = GroupKFold(folds).split(ids, groups=groups.loc[ids])
    for a, b in iterator:
        yield ids[a], ids[b]


def choose(item, groups, train, folds=3):
    """Select only using inner validation; never use outer TEST."""
    partitions = list(splits(train, folds=folds))
    scores = []
    for index, candidate in enumerate(CANDIDATES):
        rows = []
        for a, b in partitions:
            pred, _, keep, _ = fit_predict(item, groups, a, b, candidate)
            rows.append({**metrics(item.y.loc[b], pred), "train_rows": len(keep)})
        scores.append({"candidate": index, "policy": candidate[0][0], "algorithm": candidate[1],
                       **{key: float(np.mean([r[key] for r in rows]))
                          for key in ("rmse", "mae", "r2", "train_rows")}})
    ranking = sorted(scores, key=lambda r: (r["r2"] <= .499, r["rmse"], r["mae"], -r["r2"]))
    return ranking[0]["candidate"], pd.DataFrame(ranking)


def evaluate_academic(item, groups, ids, output):
    predictions, folds, rankings = [], [], []
    for fold, (train, test) in enumerate(splits(ids), 1):
        print(f"  Académica {fold}/5 | selección interna", flush=True)
        index, ranking = choose(item, groups, train)
        pred, _, keep, _ = fit_predict(item, groups, train, test, CANDIDATES[index])
        score = metrics(item.y.loc[test], pred)
        folds.append({"fold": fold, "candidate": index, "train_rows": len(keep), **score})
        rankings.append(ranking.assign(outer_fold=fold))
        predictions.append(pd.DataFrame({"row_id": test, "fold": fold, "actual": item.y.loc[test],
                                         "predicted": pred, "group": groups.loc[test]}))
        print(f"  Académica {fold}/5 | {CANDIDATES[index][0][0]} | {CANDIDATES[index][1]} | RMSE {score['rmse']:.3f} | R2 {score['r2']:.3f}", flush=True)
        write_table(output / "academic_folds.csv", pd.DataFrame(folds))
        write_table(output / "academic_oof.csv", pd.concat(predictions, ignore_index=True))
        write_table(output / "inner_rankings.csv", pd.concat(rankings, ignore_index=True))
    oof = pd.concat(predictions, ignore_index=True)
    return {**{key: float(np.mean([f[key] for f in folds])) for key in ("rmse", "mae", "r2")},
            "global": metrics(oof.actual, oof.predicted), "negative_predictions": int(oof.predicted.lt(0).sum())}


def evaluate_spatial(item, groups, candidate, output):
    frames = []
    for fold, (train, test) in enumerate(splits(item.x.index, groups), 1):
        if set(groups.loc[train]) & set(groups.loc[test]):
            raise ValueError("Spatial group overlap")
        pred, _, keep, _ = fit_predict(item, groups, train, test, candidate)
        frame = pd.DataFrame({"row_id": test, "fold": fold, "actual": item.y.loc[test],
                              "predicted": pred, "group": groups.loc[test], "train_rows": len(keep)})
        frame["target_domain"] = population(frame.actual)
        frames.append(frame)
        print(f"  Espacial {fold}/5 | TRAIN {len(keep)} | TEST {len(test)}", flush=True)
    result = pd.concat(frames, ignore_index=True)
    write_table(output / "spatial_oof.csv", result)
    core = result.loc[result.target_domain]
    return {"full": metrics(result.actual, result.predicted),
            "negative_predictions": int(result.predicted.lt(0).sum()),
            "restricted": metrics(core.actual, core.predicted),
            "interpretation": "retrospective fixed policy; not independent model selection"}


def run(output_root=RESULTS_DIR / "model_1" / "experiments" / "reduced_training"):
    started = monotonic()
    source = local_training_source("model_1")
    digest = file_sha256(source)
    item = prepare_training_data(source)
    groups = grouped_rows(item)
    ids = item.y.index[population(item.y)]
    if len(ids) < 100 or groups.nunique() < 5:
        raise ValueError("Insufficient data for the fixed evaluation protocol")
    output = Path(output_root) / ("run_" + uuid4().hex)
    output.mkdir(parents=True, exist_ok=False)
    report = {"state": "running", "source_sha256": digest, "domain_ppm": list(DOMAIN),
              "prepared_rows": len(item.y), "academic_rows": len(ids), "groups": int(groups.nunique()),
              "candidates": [{"policy": list(p), "algorithm": a, "params": v} for p, a, v in CANDIDATES],
              "seed": SEED, "threads": THREADS, "acquisition": False, "activation": False,
              "independent_validation": False}
    write_json(output / "summary.json", report)
    print(f"\nM1 | {len(item.y)} muestras disponibles | {len(ids)} en dominio académico", flush=True)
    try:
        with native_thread_limits(THREADS):
            report["academic"] = evaluate_academic(item, groups, ids, output)
            write_json(output / "summary.json", report)
            print("  Selección final sobre datos disponibles", flush=True)
            index, ranking = choose(item, groups, ids, folds=5)
            write_table(output / "final_ranking.csv", ranking)
            candidate = CANDIDATES[index]
            report["selected_candidate"] = index
            report["spatial"] = evaluate_spatial(item, groups, candidate, output)
            # Train on the entire available corpus after applying the selected rules.
            keep, reasons = select_rows(item, groups, item.x.index, candidate[0])
            model = build_pipeline(candidate[1], DEVICE, SEED, item.schema, candidate[2], final_fit=True)
            model.fit(item.x.loc[keep], item.y.loc[keep])
            ledger = pd.DataFrame({"row_id": item.x.index, "reason": reasons,
                                   "Li_ppm": item.y, "group": groups,
                                   "source": item.raw_frame.loc[item.x.index, "source_dataset"]})
            write_table(output / "selection.csv", ledger)
            write_table(output / "training_selected.csv", item.x.loc[keep].assign(Li_icpms=item.y.loc[keep]), index=True)
            academic = report["academic"]
            report.update(training_rows=len(keep), excluded_rows=len(item.x)-len(keep),
                          algorithm=candidate[1], selection_policy=candidate[0][0],
                          academic_numeric_target_met=academic["rmse"] < 5.361 and academic["r2"] > .499)
            bundle = {"estimator": model, "schema": item.schema, "algorithm": candidate[1],
                      "features": list(item.x), "target": item.target, "target_transform": "identity",
                      "applicability_profile": applicability_profile(item.x.loc[keep], item.schema.numeric),
                      "training_domain_ppm": list(DOMAIN), "training_rows": len(keep),
                      "source_sha256": digest, "scope": "restricted_domain_candidate"}
            try:
                bundle["multivariate_domain_profile"] = fit_domain_profile(
                    item.x.loc[keep], item.schema.numeric, item.schema.categorical)
            except ValueError as exc:
                report["multivariate_profile_limitation"] = str(exc)
            if file_sha256(source) != digest:
                raise ValueError("Source changed during training")
            joblib.dump(bundle, output / "model.joblib", compress=3)
            restored = load_model_artifact(output / "model.joblib", model_group="model_1")
            sample = keep[:min(10, len(keep))]
            scored, _ = predict_model_1_frame(item.raw_frame.loc[sample], bundle=restored)
            expected = model.predict(item.x.loc[sample])
            np.testing.assert_allclose(scored.Li_icpms_predicted, expected, rtol=1e-9, atol=1e-9)
            report["inference_smoke_passed"] = True
            write_json(output / "metadata.json", {"model_group": "model_1", "algorithm": candidate[1],
                       "schema": asdict(item.schema), "model_sha256": file_sha256(output / "model.joblib"),
                       "training_rows": len(keep), "domain_ppm": list(DOMAIN), "release_eligible": False})
            report["state"] = "complete"
    except BaseException as exc:
        report.update(state="failed", error=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        report["duration_seconds"] = monotonic() - started
        write_json(output / "summary.json", report)
        write_json(output / "manifest.json", {"state": report["state"], "artifacts": {
            p.name: file_sha256(p) for p in sorted(output.iterdir()) if p.is_file() and p.name != "manifest.json"}})
        print(f"\nEvidencias: {output}", flush=True)
    print(f"Modelo: {output / 'model.joblib'} | TRAIN {report['training_rows']} | RMSE {report['academic']['rmse']:.3f} | R2 {report['academic']['r2']:.3f} | meta: {report['academic_numeric_target_met']}", flush=True)
    return output


if __name__ == "__main__":
    run()
