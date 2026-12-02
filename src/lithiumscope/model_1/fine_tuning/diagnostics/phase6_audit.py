"""Recompute descriptive phase-6 evidence from sealed spatial and academic runs.

No fits, no modification of a sealed run, no change to the candidate decision.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
from lithiumscope.model_1.fine_tuning.storage_layout import BASE, artifact, require_migrated
from lithiumscope.model_1.fine_tuning.storage_layout import _safe_directory
from lithiumscope.model_1.fine_tuning.execution.optimization import exclusive_study
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.organization.relocations import canonical_reference

DEFAULT_SUMMARY = "summary_a88d9481e442af0ebd79"


def _sealed(reader, folder, expected_state=False):
    manifest = reader.json(folder / "manifest.json")
    if expected_state and manifest.get("state") != "complete":
        raise ValueError("Unsealed protocol")
    for name, digest in manifest["outputs"].items():
        if Path(name).name != name or "/" in name or chr(92) in name:
            raise ValueError("Unsafe manifest entry")
        reader.checked(folder / name, digest)
    return manifest


def _records(frame):
    return json.loads(frame.to_json(orient="records", double_precision=15))


def _metrics(part, truth, prediction, fold):
    global_metrics = regression_metrics(part[truth], part[prediction])
    folds = [regression_metrics(group[truth], group[prediction]) for _, group in part.groupby(fold)]
    if len(folds) != 5:
        raise ValueError("Expected five outer folds")
    return {"rmse_mean": float(np.mean([v.rmse for v in folds])),
            "r2_mean": float(np.mean([v.r2 for v in folds])),
            "rmse_global": float(global_metrics.rmse), "mae_global": float(global_metrics.mae),
            "r2_global": float(global_metrics.r2)}


def _agree(computed, reported, fields):
    if not all(np.isclose(computed[k], reported[v], rtol=1e-8, atol=1e-8)
               for k, v in fields.items()):
        raise ValueError("Sealed report metrics differ from recomputed OOF")


def _aligned(frame, variant, key, fields, expected_rows):
    base = None
    for _, rows in frame.groupby(variant, sort=True):
        if len(rows) != expected_rows or rows[key].duplicated().any():
            raise ValueError("Invalid OOF cardinality")
        identity = rows.set_index(key)[fields].sort_index()
        if base is None:
            base = identity
        else:
            pd.testing.assert_frame_equal(base, identity)
    if base is None:
        raise ValueError("Empty OOF")
    return base


def spatial_audit(frame, ranking):
    truth, pred, fold = "Li_icpms_real", "Li_icpms_predicted", "outer_fold"
    _aligned(frame, "variant_id", "row_position", [truth, fold, "spatial_group", "source_dataset"], 3420)
    if frame.groupby("spatial_group")[fold].nunique().max() != 1:
        raise ValueError("Spatial group crosses outer folds")
    ranking = ranking.set_index("algorithm")
    output = {}
    for name, rows in frame.groupby("variant_id"):
        metrics = _metrics(rows, truth, pred, fold)
        _agree(metrics, ranking.loc[name], {"rmse_mean": "rmse_mean", "r2_mean": "r2_mean",
               "rmse_global": "oof_rmse", "mae_global": "oof_mae", "r2_global": "oof_r2"})
        squared = (rows[pred] - rows[truth]) ** 2
        total = float(squared.sum())
        folds = []
        for number, test in rows.assign(squared_error=squared).groupby(fold):
            train = rows.loc[rows[fold].ne(number), truth]
            extreme = test.loc[test[truth].gt(train.max())]
            groups = test.groupby(["source_dataset", "spatial_group"]).squared_error.sum().sort_values(ascending=False)
            fold_sse = float(test.squared_error.sum())
            folds.append({"fold": int(number), "n_test": len(test), "n_train": len(train),
                          "train_max": float(train.max()), "test_max": float(test[truth].max()),
                          "rmse": float(np.sqrt(fold_sse / len(test))),
                          "sse_share": fold_sse / total if total else 0.,
                          "above_train_max_n": len(extreme),
                          "above_train_max_global_sse_share": float(extreme.squared_error.sum()) / total if total else 0.,
                          "largest_group_fold_sse_share": float(groups.iloc[0]) / fold_sse if fold_sse else 0.,
                          "largest_group": list(groups.index[0])})
        output[name] = {"metrics": metrics, "folds": folds,
                        "guard_reason": str(ranking.loc[name, "scientific_candidate_reason"])}
    return output


def academic_audit(frame, summary):
    _aligned(frame, "variant_id", "row_id", ["truth", "fold", "group"], 3263)
    summary = summary.set_index("variant_id")
    output = {}
    for name, rows in frame.groupby("variant_id"):
        metrics = _metrics(rows, "truth", "prediction", "fold")
        _agree(metrics, summary.loc[name], {"rmse_mean": "rmse_mean", "r2_mean": "r2_mean",
               "rmse_global": "global_rmse", "mae_global": "global_mae", "r2_global": "global_r2"})
        output[name] = {"role": str(summary.loc[name, "role"]), **metrics,
                        "numeric_rmse_target_met": metrics["rmse_mean"] < 5.361,
                        "numeric_r2_target_met": metrics["r2_mean"] > .499}
    return output


def search_audit(table, parameters):
    counters = ["attempted", "completed", "pruned", "failed", "evaluated_inner_folds"]
    summary = table.groupby("variant_id")[counters].sum().reset_index()
    last = table.assign(late_best=table.best_trial >= table.attempted * .75).groupby("variant_id").late_best.sum()
    summary["best_in_last_quarter"] = summary.variant_id.map(last)
    choices = parameters.loc[parameters.parameter.eq("treatment_policy")]
    treatments = choices.groupby(["variant_id", "value"]).size().rename("folds").reset_index()
    return {"search": _records(summary), "selected_treatments": _records(treatments)}


def audit(root, summary_id):
    reader = Reader(root)
    base = reader.root / BASE
    require_migrated(base)
    consolidated = artifact(base, "summary", summary_id)
    manifest = _sealed(reader, consolidated)
    report = reader.json(consolidated / "summary.json")
    if manifest["report"] != report or report["state"] != "complete":
        raise ValueError("Consolidated report differs")
    folders = {kind: artifact(base, kind, report[f"{kind}_run"]) / "evidence"
               for kind in ("spatial", "academic")}
    for folder in folders.values():
        _sealed(reader, folder, expected_state=True)
    spatial, academic = folders["spatial"], folders["academic"]
    data = {
        "schema_version": 1, "scope": "descriptive_retroactive_no_fits",
        "summary_id": summary_id, "fits": 0, "promotion": False, "independent_holdout": False,
        "spatial": spatial_audit(reader.csv(spatial / "predictions.csv"),
                                 reader.csv(spatial / "ranking.csv")),
        "academic": academic_audit(reader.csv(academic / "predictions.csv"),
                                   reader.csv(academic / "summary.csv")),
        "spatial_optimization": search_audit(reader.csv(spatial / "optimization.csv"),
                                             reader.csv(spatial / "fold_parameters.csv")),
        "academic_optimization": search_audit(reader.csv(academic / "optimization.csv"),
                                              reader.csv(academic / "parameters.csv")),
        "paired_phase5_sse": _records(reader.csv(spatial / "paired_phase5.csv").groupby(
            "variant_id").delta_sse.sum().reset_index()),
        "reference_checks": _records(reader.csv(spatial / "reference_checks.csv")),
        "decision": reader.json(spatial / "development_decision.json"),
    }
    unresolved = []
    for name, expected in report["inputs"].items():
        try:
            reader.checked(reader.root / name, expected)
        except (OSError, ValueError) as exc:
            unresolved.append({"logical": name, "canonical": canonical_reference(name),
                               "expected_sha256": expected, "reason": type(exc).__name__})
    logs = []
    for kind, folder in folders.items():
        run = reader.json(folder.parent / "run.json")
        for key in ("operation_log", "resources_log"):
            path = run["summary"][key]
            try:
                reader.checked(reader.root / path)
                state = "present"
            except (OSError, ValueError):
                state = "unavailable"
            logs.append({"protocol": kind, "kind": key, "path": path, "state": state})
    reader.verify()
    data.update({"unresolved_summary_inputs": unresolved, "logs": logs, "verified_inputs": reader.hashes,
                 "state": "complete" if not unresolved and all(x["state"] == "present" for x in logs) else "partial"})
    return data


def publish(root, summary_id=DEFAULT_SUMMARY):
    root = Path(root).resolve(strict=True)
    report = audit(root, summary_id)
    identity = canonical_json_hash(report)
    destination = artifact(root / BASE, "diagnosis", f"diagnosis_phase6_{identity[:20]}")
    _safe_directory(destination, root)
    with exclusive_study(destination / "publication"):
        path = destination / "report.json"
        manifest_path = destination / "manifest.json"
        if manifest_path.exists():
            if json.loads(path.read_text(encoding="utf-8")) != report:
                raise ValueError("Existing audit differs")
            expected = json.loads(manifest_path.read_text(encoding="utf-8"))["outputs"]["report.json"]
            if file_sha256(path) != expected:
                raise ValueError("Audit checksum differs")
            return destination
        write_json(path, report)
        write_json(manifest_path, {"state": report["state"], "identity": identity,
                                   "outputs": {"report.json": file_sha256(path)}, "fits": 0})
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT)
    parser.add_argument("--summary-id", default=DEFAULT_SUMMARY)
    args = parser.parse_args()
    print(f"Diagnóstico de fase 6: {publish(args.root, args.summary_id)}")


if __name__ == "__main__":
    main()
