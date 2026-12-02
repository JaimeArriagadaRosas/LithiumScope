"""Reconstruct and verify the previously evaluated academic population."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold

from lithiumscope.core.scientific.optimization.optuna_contract import validate_splits
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.experiments.model_1.protocols.cohorts import cohort
from lithiumscope.experiments.model_1.studies.expansion.academic_bridge import PILOT, check_pilot
from lithiumscope.model_1.validation.reference_checkpoint import RUN, MANIFEST_SHA, SOURCE_SHA
from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES, EFFECTIVE_CONFIG
from lithiumscope.model_1.methodology.reference_benchmarks import OASIS_M1

SEED = EFFECTIVE_CONFIG["academic"]["seed"]
FOLDS = EFFECTIVE_CONFIG["academic"]["outer_folds"]
TRIALS = EFFECTIVE_CONFIG["academic"]["trials_per_fold"]
STARTUP_TRIALS = EFFECTIVE_CONFIG["academic"]["startup_trials"]
WARMUP_FOLDS = EFFECTIVE_CONFIG["academic"]["warmup_folds"]
CONTROLS = ("hgb_canonical", "ridge_high_support")
VERSION = "academic_nested_random_v1"


def academic_contract():
    return {"version": VERSION, "pilot": PILOT, "source_sha256": SOURCE_SHA,
            "rows": 3263, "outer_folds": FOLDS, "inner_folds": FOLDS,
            "seed": SEED, "trials_per_fold": TRIALS, "families": list(FAMILIES),
            "startup_trials": STARTUP_TRIALS, "warmup_folds": WARMUP_FOLDS,
            "objective": "mean_inner_rmse_ppm", "spatial_centers_reused": False,
            "max_inner_fits": len(FAMILIES) * FOLDS * FOLDS * TRIALS,
            "max_outer_fits": len(FAMILIES) * FOLDS,
            "historical_controls": list(CONTROLS), "benchmark": dict(OASIS_M1),
            "direct_comparability": False, "spatial_overlap_allowed": True,
            "target_defined_historical_cohort": True,
            "independent_holdout": False, "release_eligible": False,
            "promotion": False, "execution_authorized": False}


def random_splits(x, y, *, seed=SEED, folds=FOLDS):
    if not x.index.is_unique:
        raise ValueError("Academic row identities are not unique")
    return validate_splits(list(KFold(folds, shuffle=True, random_state=seed).split(x)), x, y)


def align_academic(table, x, y, groups, splits):
    ids = pd.Index(x.index.astype(str))
    if not ids.is_unique or not x.index.equals(y.index) or not x.index.equals(groups.index):
        raise ValueError("Invalid academic observation identity")
    if not table.row_id.is_unique or set(table.row_id) != set(ids) or len(table) != len(ids):
        raise ValueError("Academic OOF population differs")
    table = table.set_index("row_id").loc[ids].reset_index(names="row_id")
    fold_ids = np.zeros(len(x), dtype=int)
    for fold, (_, te) in enumerate(splits, 1):
        fold_ids[te] = fold
    if (not np.array_equal(table.fold, fold_ids)
            or not np.array_equal(table.group.astype(str), groups.astype(str))
            or not np.allclose(table.truth, y, rtol=0, atol=1e-8)
            or not np.isfinite(table.prediction).all()):
        raise ValueError("Academic OOF partition, truth or group differs")
    return table


def summarize(table):
    metrics = [regression_metrics(part.truth, part.prediction) for _, part in table.groupby("fold")]
    if len(metrics) != FOLDS or not np.isfinite([m.r2 for m in metrics]).all():
        raise ValueError("Incomplete academic metrics")
    return {"rmse_mean": float(np.mean([m.rmse for m in metrics])),
            "rmse_std": float(np.std([m.rmse for m in metrics], ddof=1)),
            "r2_mean": float(np.mean([m.r2 for m in metrics])),
            "r2_std": float(np.std([m.r2 for m in metrics], ddof=1)),
            **{f"global_{k}": v for k, v in regression_metrics(table.truth, table.prediction).to_dict().items()}}


@dataclass(frozen=True)
class AcademicData:
    x: pd.DataFrame
    y: pd.Series
    groups: pd.Series
    schema: object
    splits: list
    controls: dict
    report: dict


def prepare_academic(root, source, canonical):
    """No fits; canonical is the already verified full-domain prepared cohort."""
    reader = Reader(root)
    reader.checked(Path(source), SOURCE_SHA)
    prepared, keep, domain = cohort(source)
    pd.testing.assert_frame_equal(prepared.x, canonical.x, check_exact=True)
    pd.testing.assert_series_equal(prepared.y, canonical.y, check_exact=True)
    pd.testing.assert_series_equal(prepared.groups, canonical.groups, check_exact=True)
    if prepared.schema != canonical.schema or len(keep) != 3420 or int(keep.sum()) != 3263:
        raise ValueError("Frozen academic cohort differs")
    x, y, groups = (value.loc[keep].copy() for value in (prepared.x, prepared.y, prepared.groups))
    splits = random_splits(x, y)
    pilot = reader.root / "results/generalization/model_1_oasis_like" / PILOT
    actual_pilot = reader.checked(pilot / "manifest.json").parent
    reader.checked(pilot / "predictions.csv")
    previous, _ = check_pilot(actual_pilot, x, y, groups, splits, SOURCE_SHA, domain)
    controls = {"academic_pilot": align_academic(previous, x, y, groups, splits)}
    archive = reader.root / "results/generalization/model_1_integral_spatial_recovery" / RUN
    manifest = reader.json(archive / "manifest.json", MANIFEST_SHA)
    historical = reader.csv(archive / "predictions.csv", manifest["outputs"]["predictions.csv"],
                            dtype={"row_id": str, "group": str})
    for name in CONTROLS:
        part = historical.loc[historical.protocol.eq("academic") & historical.policy.eq(name)]
        controls[name] = align_academic(part, x, y, groups, splits)
    reader.verify()
    report = {"state": "complete", "policy": academic_contract(), "domain": domain,
              "controls": {name: summarize(table) for name, table in controls.items()},
              "partitions": [{"fold": fold, "train_ids": x.index[tr].astype(str).tolist(),
                              "test_ids": x.index[te].astype(str).tolist(),
                              "shared_spatial_groups": len(set(groups.iloc[tr]) & set(groups.iloc[te]))}
                             for fold, (tr, te) in enumerate(splits, 1)],
              "inputs": reader.hashes, "fits": 0, "promotion": False}
    return AcademicData(x, y, groups, prepared.schema, splits, controls, report)
