"""Predeclare a paired development study. This module never fits estimators."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from importlib.metadata import version
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

import pandas as pd
from sklearn.model_selection import GroupKFold

from lithiumscope.datasets.management.candidate_paths import candidate_root
from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.core.execution.resume import _scientific_code_fingerprint
from lithiumscope.core.reproducibility.checkpoint_identity import _data_identity
from lithiumscope.datasets.management.snapshots import verify_snapshot
from lithiumscope.datasets.management.sources.local import local_training_source
from lithiumscope.model_1.diagnostics.data_lifecycle import (
    CANDIDATE, PREPARED, changed_columns, prepared_reference, same_frame,
)
from lithiumscope.model_1.diagnostics.grouping_policy_review import VERSION, DATA_SHA
from lithiumscope.model_1.preparation.policy import CANDIDATE_POLICY, GROUPED_POLICY
from lithiumscope.model_1.preparation.training_data import prepare_training_data

FROZEN_SHA = "94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94"
METADATA_SHA = "7bee44de5c8e247d248e17eab1cfd2e2caab4bff63e2a7b8dc50c1c50a31cfd5"
ARMS = ("A_frozen", "B_metadata", "C_lithology", "D_analytical")
EXTRA_ROWS = [3749, 3750, 3751]
PARAMETERS = {
    "random_forest": {"n_estimators": 350, "max_depth": None, "min_samples_split": 2,
                      "min_samples_leaf": 1, "max_features": 1.0, "bootstrap": True,
                      "criterion": "squared_error", "random_state": 42, "n_jobs": 4},
    "hist_gradient_boosting": {"learning_rate": 0.06, "max_iter": 350,
                               "max_leaf_nodes": 31, "min_samples_leaf": 20,
                               "l2_regularization": 0.1, "early_stopping": False,
                               "loss": "squared_error", "random_state": 42},
}


def paired_partitions(common, groups, *, folds=5):
    """Use one grouping for all arms; hold extra rows out with their group."""
    if (not common.is_unique or not groups.index.is_unique or groups.isna().any()
            or not common.isin(groups.index).all() or not len(common)):
        raise ValueError("Unique complete common and extended group identity required")
    base_groups = groups.loc[common]
    extras = groups.index.difference(common, sort=False)
    if not groups.loc[extras].isin(base_groups.unique()).all():
        raise ValueError("Extra row belongs to an unrepresented group; revise protocol")
    if base_groups.nunique() < folds:
        raise ValueError("Insufficient groups for paired comparison")
    result = []
    for fold, (tr, te) in enumerate(GroupKFold(n_splits=folds).split(
            [0] * len(common), groups=base_groups), 1):
        train, test = common[tr], common[te]
        tg, vg = set(groups.loc[train]), set(groups.loc[test])
        if tg & vg or set(train) & set(test):
            raise ValueError("Common TRAIN/TEST intersection")
        extra_train = extras[groups.loc[extras].isin(tg).to_numpy()]
        extra_test = extras[groups.loc[extras].isin(vg).to_numpy()]
        extended_train = train.append(extra_train)
        extended_test = test.append(extra_test)
        if set(groups.loc[extended_train]) & set(groups.loc[extended_test]):
            raise ValueError("Extended TRAIN/TEST group intersection")
        if len(extended_train) + len(extended_test) != len(groups):
            raise ValueError("Incomplete extended fold")
        result.append({"fold": fold, "common_train": list(map(int, train)),
                       "common_test": list(map(int, test)),
                       "analytical_extra_train": list(map(int, extra_train)),
                       "analytical_extra_reserved": list(map(int, extra_test))})
    tests = [i for fold in result for i in fold["common_test"]]
    reserved = [i for fold in result for i in fold["analytical_extra_reserved"]]
    if sorted(tests) != sorted(map(int, common)) or sorted(reserved) != sorted(map(int, extras)):
        raise ValueError("Each row must be reserved exactly once")
    return result


def compare_arms(arms, reference):
    a, b, c, d = (arms[name] for name in ARMS)
    common = a.x.index
    ref_x, ref_y, ref_groups = reference
    if len(common) != 3420 or len(d.x) != 3423 or len(a.x.columns) != 33:
        raise ValueError("Reviewed cohort dimensions changed")
    for item in (a, b, c, d):
        if (not item.x.index.is_unique or not item.x.index.equals(item.y.index)
                or item.groups is None or not item.x.index.equals(item.groups.index)
                or list(item.x) != list(a.x) or item.schema.preprocessing_policy != "stable_v1"):
            raise ValueError("Arm schema or row identity differs")
    if not all(common.equals(item.x.index) for item in (b, c)):
        raise ValueError("Common arms differ in row order")
    if sorted(d.x.index.difference(common)) != EXTRA_ROWS or not common.isin(d.x.index).all():
        raise ValueError("Analytical additional rows differ")
    if not all(same_frame(item.y.loc[common].to_frame("target"), a.y.to_frame("target"))
               for item in (b, c, d)):
        raise ValueError("Common target differs")
    if not (same_frame(a.x, ref_x) and
            same_frame(a.y.to_frame("target"), ref_y.to_frame("target")) and
            same_frame(a.groups.to_frame("group"), ref_groups.to_frame("group"))):
        raise ValueError("Frozen historical reference differs")
    changes = {"A_to_B": changed_columns(a.x, b.x),
               "B_to_C": changed_columns(b.x, c.x),
               "C_to_D_common": changed_columns(c.x, d.x.loc[common])}
    if changes != {"A_to_B": ["Rock_type"], "B_to_C": ["Rock_type"],
                   "C_to_D_common": ["MgO", "Mg_Number"]}:
        raise ValueError("Unexpected changes between treatments: " + str(changes))
    if d.groups.nunique() != 239 or any(
            d.groups.loc[item.groups.index].groupby(item.groups).nunique().gt(1).any()
            for item in (a, b, c)):
        raise ValueError("Common grouping fragments reviewed spatial groups")
    return changes, paired_partitions(common, d.groups)


def build_plan(metadata_folder, analytical_folder, historical_folder, output_root):
    frozen = local_training_source("model_1")
    metadata, analytical = verify_snapshot(metadata_folder), verify_snapshot(analytical_folder)
    if (file_sha256(frozen) != FROZEN_SHA
            or metadata["version_id"] != CANDIDATE or metadata["data_sha256"] != METADATA_SHA
            or analytical["version_id"] != VERSION or analytical["data_sha256"] != DATA_SHA):
        raise ValueError("Exact reviewed sources required")
    cfg = load_config("model_1")
    if (cfg["validation"]["outer_folds"] != 5 or cfg["validation"]["random_seed"] != 42
            or cfg["data"]["preparation_version"] != 2):
        raise ValueError("Reviewed study configuration differs")
    code = _scientific_code_fingerprint("model_1")
    reference = prepared_reference(historical_folder, FROZEN_SHA)
    mpath, dpath = metadata_folder / "dataset.csv", analytical_folder / "dataset.csv"
    arms = dict(zip(ARMS, [
        prepare_training_data(frozen),
        prepare_training_data(mpath),
        prepare_training_data(mpath, preparation_policy=CANDIDATE_POLICY),
        prepare_training_data(dpath, preparation_policy=GROUPED_POLICY),
    ], strict=True))
    changes, partitions = compare_arms(arms, reference)
    if (verify_snapshot(metadata_folder) != metadata or verify_snapshot(analytical_folder) != analytical
            or file_sha256(frozen) != FROZEN_SHA or load_config("model_1") != cfg
            or _scientific_code_fingerprint("model_1") != code):
        raise ValueError("Study inputs changed during planning")
    payload = {
        "schema_version": 1, "scope": "paired_development_plan_only",
        "source_sha256": dict(zip(ARMS, [FROZEN_SHA, METADATA_SHA, METADATA_SHA, DATA_SHA], strict=True)),
        "source_versions": {"metadata": CANDIDATE, "analytical": VERSION},
        "historical_prepared_id": historical_folder.name,
        "historical_manifest_sha256": file_sha256(historical_folder / "manifest.json"),
        "config": cfg, "code_sha256": code, "planner_sha256": file_sha256(Path(__file__)),
        "environment": {"python": sys.version.split()[0],
                        **{p: version(p) for p in ("numpy", "pandas", "scikit-learn", "joblib")}},
        "algorithms": PARAMETERS, "thread_budget": 4,
        "arms": {name: {"schema": asdict(item.schema), "matrix": _data_identity(item.x),
                        "target": _data_identity(item.y), "rows": len(item.x)}
                 for name, item in arms.items()},
        "grouping": "spatial_cross_source_name_v1",
        "group_identity": _data_identity(arms["D_analytical"].groups),
        "partitions": partitions, "changes": changes,
        "metrics": ["global_oof_rmse", "mean_fold_rmse", "mae", "r2", "group_rmse", "high_li_mae"],
        "high_li_definition": ">= 100 ppm (fixed reporting threshold; not a selection rule)",
        "target_transform": "identity", "preprocessing_fit_scope": "train_only",
        "hyperparameter_selection": False, "synthetic_rows": 0,
        "planned_fits": len(ARMS) * len(PARAMETERS) * len(partitions),
        "training_admission_authorized": False, "promotion": False,
    }
    plan_id = canonical_json_hash(payload)
    sizes = [{"fold": f["fold"], "common_train": len(f["common_train"]),
              "common_test": len(f["common_test"]),
              "analytical_extra_train": f["analytical_extra_train"],
              "analytical_extra_reserved": f["analytical_extra_reserved"]} for f in partitions]
    report = {"state": "plan_ready", "plan_id": plan_id, "common_test_rows": 3420,
              "extended_rows": 3423, "groups": 239, "predictors": 33, "changes": changes,
              "folds": sizes, "algorithms": list(PARAMETERS), "planned_fits": payload["planned_fits"],
              "fits": 0, "training_admission_authorized": False, "production_changed": False,
              "limitations": ["Development comparison, not independent external validation",
                              "Extra rows excluded from primary TEST metric; reserved with their groups",
                              "Publication independence not certified",
                              "Separate authorization and execution implementation required"]}
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("plan_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        stage = Path(temp) / destination.name
        stage.mkdir()
        (stage / "plan.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        (stage / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        artifacts = {p.name: file_sha256(p) for p in sorted(stage.iterdir())}
        (stage / "manifest.json").write_text(json.dumps({"plan_id": plan_id, "artifacts": artifacts}, indent=2), encoding="utf-8")
        stage.rename(destination)
    return destination, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "metadata" / CANDIDATE)
    parser.add_argument("--analytical", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "analytical" / VERSION)
    parser.add_argument("--historical", type=Path, default=PROJECT_ROOT / "data/processed/model_1/prepared_versions" / PREPARED)
    args = parser.parse_args()
    folder, report = build_plan(args.metadata, args.analytical, args.historical,
                                RESULTS_DIR / "model_1/diagnostics/paired_ablation_plan")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
