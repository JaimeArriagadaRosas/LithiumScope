"""Isolated paired development experiment. Default invocation is strictly no-fit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from time import monotonic
from uuid import uuid4

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from lithiumscope.datasets.management.candidate_paths import candidate_root
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.experiments.generalization.domain import predictor_support
from lithiumscope.model_1.training.preprocessing.encoding import ExplicitCategoryEncoder
from lithiumscope.resources.allocation.runtime import native_thread_limits
from lithiumscope.resources.monitoring.monitor import monitor_operation
from lithiumscope.results.atomic_exports import write_json, write_table
from . import paired_plan as design
from . import paired_contract, paired_metrics


def make_study_pipeline(schema, algorithm, params):
    # Reuse the stable_v1 component implementations without stripping policy
    # identity or changing the guarded ordinary training factory.
    if schema.preprocessing_policy != "stable_v1" or schema.preparation_version != 2:
        raise ValueError("Reviewed stable_v1 schema required")
    if params != design.PARAMETERS.get(algorithm):
        raise ValueError("Unreviewed algorithm parameters")
    transformer = ColumnTransformer([
        ("numeric", Pipeline([("imputer", SimpleImputer(strategy="median", keep_empty_features=True))]),
         schema.numeric),
        ("categorical", ExplicitCategoryEncoder(), schema.categorical),
    ], remainder="drop", sparse_threshold=0.0)
    cls = {"random_forest": RandomForestRegressor,
           "hist_gradient_boosting": HistGradientBoostingRegressor}[algorithm]
    return Pipeline([("preprocessor", transformer), ("estimator", cls(**params))])


def fold_rows(fold, arm, groups):
    train, test = list(fold["common_train"]), list(fold["common_test"])
    extra = []
    if arm == "D_analytical":
        train += fold["analytical_extra_train"]
        extra = list(fold["analytical_extra_reserved"])
    if (len(set(train)) != len(train) or len(set(test + extra)) != len(test + extra)
            or set(train) & set(test + extra)
            or set(groups.loc[train]) & set(groups.loc[test + extra])):
        raise ValueError("TRAIN/TEST isolation failed")
    return train, test, extra


def evaluate_fold(item, groups, fold, arm, algorithm, params):
    train, test, extra = fold_rows(fold, arm, groups)
    reserved = test + extra
    x, y = item.x.loc[train], item.y.loc[train]
    held = item.x.loc[reserved]
    pipeline = make_study_pipeline(item.schema, algorithm, params)
    start = monotonic()
    pipeline.fit(x, y)
    pred = np.asarray(pipeline.predict(held), dtype=float)
    if pred.shape != (len(reserved),) or not np.isfinite(pred).all():
        raise ValueError("Nonfinite or misaligned predictions")
    support = predictor_support(x, held, item.schema.numeric, item.schema.categorical)
    frame = pd.DataFrame({
        "algorithm": algorithm, "arm": arm, "fold": fold["fold"], "row_id": reserved,
        "evaluation": ["common"] * len(test) + ["extra_reserved"] * len(extra),
        "group": groups.loc[reserved].to_numpy(),
        "actual": item.y.loc[reserved].to_numpy(float), "predicted": pred,
        "train_rows": len(train), "train_target_max": float(y.max()), **support,
    })
    frame["above_train_target_max"] = frame.actual.gt(frame.train_target_max)
    return frame, {"algorithm": algorithm, "arm": arm, "fold": fold["fold"],
                   "train_rows": len(train), "test_rows": len(test), "extra_reserved": len(extra),
                   "duration_seconds": monotonic() - start}


def execution_identity(plan_id):
    modules = (Path(__file__), Path(paired_contract.__file__), Path(paired_metrics.__file__),
               Path(design.__file__))
    return {"plan_id": plan_id, "executor_code": {p.name: file_sha256(p) for p in modules},
            "support_code": file_sha256(Path(predictor_support.__code__.co_filename)),
            "threadpoolctl_version": __import__("importlib.metadata", fromlist=["version"]).version("threadpoolctl")}


def run(plan_folder, metadata, analytical, historical, output_root, *, execute=False, authorization=None):
    paired_contract.require_authorization(execute, authorization)
    plan = paired_contract.read_plan(plan_folder)
    arms = paired_contract.reconstruct(plan, metadata, analytical, historical)
    identity = execution_identity(paired_contract.REVIEWED_PLAN)
    signature = canonical_json_hash(identity)
    if not execute:
        return {"state": "execution_preflight_passed", "plan_id": identity["plan_id"],
                "execution_signature": signature, "planned_fits": plan["planned_fits"],
                "fits": 0, "training_admission_authorized": False,
                "production_changed": False}
    destination = output_root / ("run_" + uuid4().hex)
    destination.mkdir(parents=True, exist_ok=False)
    report = {"state": "running", "scope": "paired_development_only", "identity": identity,
              "execution_signature": signature, "planned_fits": plan["planned_fits"],
              "fits_completed": 0, "independent_validation": False, "promotion": False,
              "production_changed": False, "ordinary_training_admission": False}
    write_json(destination / "report.json", report)
    write_json(destination / "plan.json", plan)
    predictions, timings = [], []
    try:
        with monitor_operation(destination / "resources.jsonl", metadata={"thread_budget": 4,
                               "execution_signature": signature}), native_thread_limits(4):
            for fold in plan["partitions"]:
                for algorithm, params in design.PARAMETERS.items():
                    for arm in design.ARMS:
                        print(f"  [{len(timings)+1}/40] {algorithm} | {arm} | fold {fold['fold']}", flush=True)
                        frame, timing = evaluate_fold(arms[arm], arms["D_analytical"].groups,
                                                      fold, arm, algorithm, params)
                        predictions.append(frame)
                        timings.append(timing)
                        write_table(destination / "predictions.csv", pd.concat(predictions, ignore_index=True))
                        write_table(destination / "timings.csv", pd.DataFrame(timings))
                        report["fits_completed"] = len(timings)
                        write_json(destination / "report.json", report)
            table = pd.concat(predictions, ignore_index=True)
            results = paired_metrics.summarize(table, plan)
            for name, frame in zip(("summary", "fold_metrics", "group_metrics", "paired_deltas"), results, strict=True):
                write_table(destination / (name + ".csv"), frame)
            write_table(destination / "extra_reserved.csv", table.loc[table.evaluation.eq("extra_reserved")])
        if len(timings) != plan["planned_fits"] or execution_identity(identity["plan_id"]) != identity:
            raise ValueError("Incomplete campaign or executor identity changed")
        # The inputs are held in memory during fitting; check provenance again before marking complete.
        paired_contract.read_plan(plan_folder)
        from lithiumscope.datasets.management.snapshots import verify_snapshot
        from lithiumscope.datasets.management.sources.local import local_training_source
        from lithiumscope.core.configuration.loading import load_config
        from lithiumscope.core.execution.resume import _scientific_code_fingerprint
        if (verify_snapshot(metadata)["data_sha256"] != design.METADATA_SHA
                or verify_snapshot(analytical)["data_sha256"] != design.DATA_SHA
                or file_sha256(local_training_source("model_1")) != design.FROZEN_SHA
                or load_config("model_1") != plan["config"]
                or _scientific_code_fingerprint("model_1") != plan["code_sha256"]):
            raise ValueError("Inputs changed during execution")
        report["state"] = "complete"
    except BaseException as exc:
        report["state"] = "partial"
        report["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        write_json(destination / "report.json", report)
        write_json(destination / "manifest.json", {"execution_signature": signature,
                   "state": report["state"], "artifacts": {p.name: file_sha256(p)
                   for p in sorted(destination.iterdir()) if p.is_file() and p.name != "manifest.json"}})
    return {"directory": str(destination), **report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "metadata" / design.CANDIDATE)
    parser.add_argument("--analytical", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "analytical" / design.VERSION)
    parser.add_argument("--historical", type=Path, default=PROJECT_ROOT / "data/processed/model_1/prepared_versions" / design.PREPARED)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--authorize-plan")
    args = parser.parse_args()
    report = run(args.plan, args.metadata, args.analytical, args.historical,
                 RESULTS_DIR / "model_1/diagnostics/paired_ablation_runs",
                 execute=args.execute, authorization=args.authorize_plan)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
