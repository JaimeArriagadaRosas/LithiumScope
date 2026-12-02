"""M1 restricted-domain treatment screen and final spatial comparison."""
from __future__ import annotations

from copy import deepcopy
import json
import numpy as np
import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR, MODELS_DIR
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.model_1.training.factory import build_pipeline
from lithiumscope.model_1.training.preprocessing.row_selection import selection_for
from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator
from lithiumscope.model_1.validation.spatial import materialize_regression_splits
from lithiumscope.results.atomic_exports import write_json, write_table

POLICY = "m1_oasis_domain_reduction_v1"
FAMILIES = ("random_forest", "hist_gradient_boosting")


def effective_config(config):
    cfg = deepcopy(config)
    settings = cfg["reduced_training"]
    targets = settings["cohort_targets"]
    if (len(targets) != 3 or targets[0] is not None or
            any(type(v) is not int or v < 1 for v in targets[1:]) or targets[1] <= targets[2]):
        raise ValueError("Invalid M1 treatment targets")
    cfg["validation"].update(prefer_spatial_groups=False, allow_random_fallback=True)
    cfg["optimization"]["treatment_search_profile"] = "reduced_nonnegative_v1"
    # Keep baseline benefit; do not impose the historical full-domain guards.
    cfg["competition"].pop("development_gate", None)
    return cfg


def _selection(prepared, config, target):
    cfg = deepcopy(config)
    cfg["reduced_training"].update(active=True, selected_target=target)
    return selection_for(prepared, cfg)


def _fit(prepared, train, test, family, params, device, policy, seed):
    x, y, groups = policy.select(prepared.x.iloc[train], prepared.y.iloc[train])
    if not x.index.intersection(prepared.x.iloc[test].index).empty:
        raise ValueError("Selection intersects TEST")
    estimator = build_pipeline(family, device, seed, prepared.schema, params)
    fit_regression_estimator(estimator, x, y, groups)
    pred = np.asarray(estimator.predict(prepared.x.iloc[test]), float)
    if not np.isfinite(pred).all() or (pred < 0).any():
        raise ValueError("Invalid M1 prediction")
    return pred, len(x)


def screen_treatments(prepared, config, device, context):
    """At most 30 fixed fits, identical TEST population; development evidence."""
    cfg = effective_config(config)
    settings = cfg["reduced_training"]
    if prepared.target_domain is None or prepared.validation_strategy != "kfold_random":
        raise ValueError("Restricted cohort/protocol missing")
    if len(prepared.y) < settings["reference_rows"]:
        print("[AVISO] Población menor que referencia; sin mínimo artificial.")
    seed = int(cfg["validation"]["random_seed"])
    report_path = context.manifests / "reduced_training.json"
    table_path = context.tables / "reduced_treatment_screen.csv"
    identity = {"policy": POLICY, "source_sha256": prepared.audit.dataset_sha256,
                "domain_ppm": list(prepared.target_domain), "rows": len(prepared.y),
                "seed": seed, "targets": settings["cohort_targets"], "families": list(FAMILIES),
                "training_signature": context.tracker.payload["summary"]["training_signature"]}
    if report_path.is_file():
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if report["identity"] != identity or report["table_sha256"] != file_sha256(table_path):
            raise ValueError("Treatment screen identity differs")
    else:
        records = []
        for target in settings["cohort_targets"]:
            name = "trim_only" if target is None else f"balanced_{target}"
            policy = _selection(prepared, cfg, target)
            for family in FAMILIES:
                for fold, (train, test) in enumerate(prepared.outer_splits, 1):
                    pred, retained = _fit(prepared, train, test, family,
                        {"treatment_policy": "nonnegative"}, device, policy, seed)
                    metrics = regression_metrics(prepared.y.iloc[test], pred).to_dict()
                    records.append({"treatment": name, "algorithm": family, "fold": fold,
                                    "train_retained": retained, "test_rows": len(test), **metrics})
                    print(f"  {name} | {family} | fold {fold} | RMSE {metrics['rmse']:.4f}", flush=True)
        table = pd.DataFrame(records)
        write_table(table_path, table)
        ranking = table.groupby("treatment").agg(rmse=("rmse", "mean"), mae=("mae", "mean"),
                                                  r2=("r2", "mean"), fits=("fold", "size"))
        if len(ranking) != 3 or not ranking.fits.eq(len(FAMILIES)*len(prepared.outer_splits)).all():
            raise ValueError("Incomplete treatment screen")
        best = ranking.sort_values(["rmse", "mae", "r2"], ascending=[True, True, False]).index[0]
        chosen = None if best == "trim_only" else int(best.split("_")[-1])
        report = {"identity": identity, "selected_target": chosen, "selected_treatment": best,
                  "table_sha256": file_sha256(table_path), "fits": len(table),
                  "comparison": ranking.reset_index().to_dict(orient="records"),
                  "independent_holdout": False, "release_eligible": False}
        write_json(report_path, report)
    if report["selected_target"] not in settings["cohort_targets"]:
        raise ValueError("Unexpected selected treatment")
    cfg["reduced_training"].update(active=True, selected_target=report["selected_target"])
    import yaml
    from lithiumscope.results.atomic_exports import write_text
    write_text(context.manifests / "reduced_effective_config.yaml", yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    print(f"[OK] Tratamiento seleccionado: {report['selected_treatment']}; {report['fits']} ajustes.")
    context.tracker.attach_summary(reduced_training=report)
    return cfg


def _archived_spatial(prepared, root):
    from lithiumscope.model_1.validation.reference_checkpoint import RUN, MANIFEST_SHA, SOURCE_SHA
    folder = root / "model_1/experiments/integration/spatial_recovery" / RUN
    path = folder / "manifest.json"
    if not path.is_file():
        raise FileNotFoundError("Reviewed spatial archive not present")
    if file_sha256(path) != MANIFEST_SHA or prepared.audit.dataset_sha256 != SOURCE_SHA:
        raise ValueError("Archived spatial reference identity differs")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    path = folder / "predictions.csv"
    if file_sha256(path) != manifest["outputs"]["predictions.csv"]:
        raise ValueError("Archived predictions hash differs")
    table = pd.read_csv(path, dtype={"row_id": str, "group": str}, float_precision="round_trip")
    part = table.loc[table.protocol.eq("spatial") & table.policy.eq("archived_svm")].set_index("row_id")
    ids = prepared.y.index.astype(str)
    if not part.index.is_unique or not set(ids) <= set(part.index):
        raise ValueError("Reference row identities differ")
    part = part.loc[ids]
    if not np.allclose(part.truth, prepared.y, rtol=0, atol=1e-8) or not np.array_equal(
            part.group.astype(str), prepared.groups.astype(str)):
        raise ValueError("Reference truth or group differs")
    folds = [(np.flatnonzero(part.fold.to_numpy() != f), np.flatnonzero(part.fold.to_numpy() == f))
             for f in sorted(part.fold.unique())]
    if len(folds) != 5 or not np.isfinite(part.prediction.to_numpy(float)).all():
        raise ValueError("Archived reference coverage differs")
    return folds, part.prediction.to_numpy(float)


def spatial_comparison(prepared, config, device, context, winner_result, seed, *, root=RESULTS_DIR):
    """Five secondary fits on the restricted population, not independent."""
    limitation = None
    try:
        folds, archived = _archived_spatial(prepared, root)
    except (OSError, ValueError, KeyError) as exc:
        limitation = str(exc)
        archived = None
        folds, _ = materialize_regression_splits(prepared.x, prepared.y, prepared.groups,
            int(config["validation"]["outer_folds"]), seed, require_groups=True)
    from lithiumscope.core.scientific.evaluation.scientific_checks import assert_group_isolation, assert_partition_coverage
    assert_partition_coverage(folds, len(prepared.y))
    policy = selection_for(prepared, config)
    predictions = np.full(len(prepared.y), np.nan)
    records = []
    for fold, (train, test) in enumerate(folds, 1):
        assert_group_isolation(train, test, prepared.groups)
        pred, retained = _fit(prepared, train, test, winner_result.algorithm,
                              winner_result.final_params, device, policy, seed)
        predictions[test] = pred
        row = {"fold": fold, "train_retained": retained, **regression_metrics(prepared.y.iloc[test], pred).to_dict()}
        if archived is not None:
            row.update({f"release_{k}": v for k, v in regression_metrics(prepared.y.iloc[test], archived[test]).to_dict().items()})
        records.append(row)
    table = pd.DataFrame(records)
    write_table(context.tables / "reduced_spatial_folds.csv", table)
    write_table(context.tables / "reduced_spatial_oof.csv", pd.DataFrame({
        "row_index": prepared.y.index, "truth": prepared.y.to_numpy(), "prediction": predictions,
        "release_prediction": archived if archived is not None else np.full(len(predictions), np.nan)}))
    report = {"candidate": regression_metrics(prepared.y, predictions).to_dict(),
              "rmse_mean": float(table.rmse.mean()), "paired_release_available": archived is not None,
              "reference_limitation": limitation, "independent_holdout": False,
              "interpretation": "fixed academic-selected parameters; restricted spatial development"}
    if archived is not None:
        report["release"] = regression_metrics(prepared.y, archived).to_dict()
        report["release_rmse_mean"] = float(table.release_rmse.mean())
    write_json(context.manifests / "reduced_spatial_comparison.json", report)
    return report


def final_training_inputs(prepared, config, device, context, winner_result, seed, target_met):
    policy = selection_for(prepared, config)
    x, y, groups = policy.select(prepared.x, prepared.y)
    ledger = pd.DataFrame({"row_index": prepared.y.index, "Li_ppm": prepared.y.to_numpy(),
                           "source": policy.sources.loc[prepared.y.index].to_numpy(),
                           "group": prepared.groups.to_numpy(),
                           "retained": prepared.y.index.isin(x.index)})
    ledger["reason"] = np.where(ledger.retained, "selected", "representative_undersampling")
    write_table(context.tables / "final_training_selection.csv", ledger)
    spatial = spatial_comparison(prepared, config, device, context, winner_result, seed)
    report = {"target_domain_ppm": list(prepared.target_domain), "training_rows": len(y),
              "evaluation_rows": len(prepared.y), "selected_cohort_target": policy.cohort_target,
              "academic_target_met": bool(target_met), "spatial_development": spatial,
              "effective_config_sha256": file_sha256(context.manifests / "reduced_effective_config.yaml")}
    if config.get("candidate_refinement", {}).get("domain_refinement"):
        from lithiumscope.model_1.fine_tuning.academic.domain_comparison import record_domain_spatial
        report["domain_comparison"] = record_domain_spatial(prepared, config, context, spatial)
    elif config.get("candidate_refinement"):
        report["refinement_comparison"] = compare_reviewed_candidate(prepared, config, context, winner_result, spatial)
    write_json(context.manifests / "reduced_final_selection.json", report)
    return x, y, groups, report


def verify_completed_reduced(context):
    report = json.loads((context.manifests / "reduced_training.json").read_text(encoding="utf-8"))
    source_run = report.get("reused_from")
    screen = (RESULTS_DIR / "model_1/runs" / source_run / "tables/reduced_treatment_screen.csv"
              if source_run else context.tables / "reduced_treatment_screen.csv")
    if (report["identity"]["training_signature"] != context.tracker.payload["summary"]["training_signature"]
            or file_sha256(screen) != report["table_sha256"]):
        raise ValueError("Completed treatment evidence differs")
    artifact = MODELS_DIR / "model_1/trained" / context.run_id
    integrity = json.loads((artifact / "artifact_integrity.json").read_text(encoding="utf-8"))["files"]
    if not {"model.joblib", "metadata.json", "final_fit_contract.json"} <= set(integrity):
        raise ValueError("Completed M1 artifact incomplete")
    for name, digest in integrity.items():
        if "/" in name or chr(92) in name or file_sha256(artifact / name) != digest:
            raise ValueError("Completed M1 artifact integrity differs")


def reuse_reviewed_treatment(config, context, *, prepared=None):
    """Reference the completed screen, never rerun or duplicate its table."""
    import yaml
    from lithiumscope.results.atomic_exports import write_text
    cfg = deepcopy(config)
    source = cfg["candidate_refinement"]
    report = deepcopy(source["source_treatment"])
    historical_identity = deepcopy(report["identity"])
    report["identity"]["training_signature"] = context.tracker.payload["summary"]["training_signature"]
    report["reused_from"] = source.get("screen_source_run", source["source_run"])
    report["fits_this_run"] = 0
    if source.get("domain_refinement"):
        if prepared is None:
            raise ValueError("Restricted domain preparation required")
        report["historical_reused_treatment_identity"] = historical_identity
        report["identity"].update(domain_ppm=list(prepared.target_domain), rows=len(prepared.y),
                                  policy="m1_fixed_academic_domain_v1")
        report["screen_scope"] = "historical_broad_cohort_only"
        report["domain_selection"] = "fixed_reference_range_no_rescreening"
    cfg["reduced_training"].update(active=True, selected_target=None)
    write_json(context.manifests / "reduced_training.json", report)
    write_text(context.manifests / "reduced_effective_config.yaml", yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    context.tracker.attach_summary(reduced_training=report)
    print("[OK] Tratamiento trim_only verificado y reutilizado; 0 ajustes de cribado.")
    return cfg


def compare_reviewed_candidate(prepared, config, context, result, spatial):
    """Keep the old candidate; report paired differences rather than automatic promotion."""
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
    ref = config["candidate_refinement"]
    reader = Reader(PROJECT_ROOT)
    folder = reader.root / "results/model_1/runs" / ref["source_run"] / "tables"
    prior = reader.csv(folder / "competition_ranking.csv", ref["evidence"]["competition_ranking.csv"])
    row = prior.loc[prior.algorithm.eq("xgboost__identity")].iloc[0]
    old = reader.csv(folder / "oof_predictions_xgboost__identity.csv",
                     ref["evidence"]["oof_predictions_xgboost__identity.csv"]).sort_values("row_position")
    current = result.fold_table
    metrics = {name: float(current[name].mean()) for name in ("rmse", "mae", "r2")}
    records = [{"metric": name, "before_mean": float(row[f"{name}_mean"]), "after_mean": metrics[name]}
               for name in metrics]
    report = {"source_run": ref["source_run"], "academic_mean": records,
              "improves_prior_rmse": metrics["rmse"] < float(row.rmse_mean),
              "academic_target_met": metrics["rmse"] <= config["reduced_training"]["academic_rmse_target"]
                  and metrics["r2"] >= config["reduced_training"]["academic_r2_target"],
              "independent_holdout": False, "promotion": False}
    truth = prepared.y.to_numpy(float)
    before = old.Li_icpms_predicted.to_numpy(float)
    after = np.asarray(result.predictions, float)
    rows = []
    for lo, hi in ((-np.inf, 10), (10,20), (20,40), (40,60), (60,80), (80,100), (100,np.inf)):
        mask = (truth > lo) & (truth <= hi)
        if not mask.any():
            continue
        rows.append({"concentration_band_ppm": f"{lo:g}–{hi:g}", "n": int(mask.sum()),
                     "before_rmse": float(np.sqrt(np.mean((truth[mask]-before[mask])**2))),
                     "after_rmse": float(np.sqrt(np.mean((truth[mask]-after[mask])**2))),
                     "before_bias": float(np.mean(before[mask]-truth[mask])),
                     "after_bias": float(np.mean(after[mask]-truth[mask]))})
    write_table(context.tables / "refinement_concentration_comparison.csv", pd.DataFrame(rows))
    old_spatial = reader.csv(folder / "reduced_spatial_oof.csv", ref["evidence"]["reduced_spatial_oof.csv"])
    new_spatial = pd.read_csv(context.tables / "reduced_spatial_oof.csv", float_precision="round_trip")
    if (spatial["paired_release_available"] and np.array_equal(old_spatial.row_index.astype(str), new_spatial.row_index.astype(str))
            and np.allclose(old_spatial.truth, new_spatial.truth, rtol=0, atol=1e-8)
            and np.allclose(old_spatial.release_prediction, new_spatial.release_prediction, rtol=0, atol=1e-8)):
        report["spatial_before"] = regression_metrics(old_spatial.truth, old_spatial.prediction).to_dict()
        report["spatial_after"] = spatial["candidate"]
    write_table(context.tables / "refinement_comparison.csv", pd.DataFrame(records))
    return report
