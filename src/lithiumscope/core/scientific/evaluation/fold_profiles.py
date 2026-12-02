"""Descriptive inspection of planned outer TRAIN subsets; no fitted transforms."""
from __future__ import annotations

import numpy as np
import pandas as pd

from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.core.scientific.evaluation.scientific_checks import assert_group_isolation, assert_partition_coverage


def fold_profiles(x: pd.DataFrame, y: pd.Series, groups: pd.Series,
                  splits: list[tuple[np.ndarray, np.ndarray]],
                  eligibility: np.ndarray | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    mask = np.ones(len(x), dtype=bool) if eligibility is None else np.asarray(eligibility, dtype=bool)
    if mask.shape != (len(x),) or len(y) != len(x) or len(groups) != len(x):
        raise ValueError("Fold profile inputs do not align")
    stats, features = [], []
    for fold, (train, test) in enumerate(splits, 1):
        train, test = np.asarray(train, dtype=int), np.asarray(test, dtype=int)
        if set(train).intersection(test) or set(groups.iloc[train]).intersection(groups.iloc[test]):
            raise ValueError("Fold profile contains train/test overlap")
        fit = train[mask[train]]
        subset = x.iloc[fit]
        target = y.iloc[fit]
        stats.append({"fold": fold, "train_rows": len(train), "fit_eligible_rows": len(fit),
                      "test_rows_reserved": len(test), "train_groups": groups.iloc[train].nunique(),
                      "test_groups": groups.iloc[test].nunique(),
                      "train_li_min": target.min(), "train_li_median": target.median(),
                      "train_li_max": target.max()})
        for name in x:
            values = subset[name]
            features.append({"fold": fold, "feature": name, "train_eligible_rows": len(fit),
                             "train_missing": int(values.isna().sum()),
                             "train_unique_present": int(values.nunique(dropna=True)),
                             "train_all_missing": bool(values.isna().all())})
    return pd.DataFrame(stats), pd.DataFrame(features)


def fold_protocol(x, y, groups, splits, *, eligible=None, endpoints=None, strategy="spatial"):
    if groups is None or not x.index.equals(y.index) or not x.index.equals(groups.index):
        raise ValueError("EDA row identity mismatch")
    if groups.isna().any() or groups.astype(str).str.strip().eq("").any():
        raise ValueError("Missing EDA spatial group")
    if not np.isfinite(np.asarray(y, dtype=float)).all():
        raise ValueError("EDA target must be finite")
    splits = list(splits)
    assert_partition_coverage(splits, len(x))
    mask = np.ones(len(x), dtype=bool) if eligible is None else np.asarray(eligible)
    if mask.shape != (len(x),) or mask.dtype.kind != "b":
        raise ValueError("EDA eligibility must be aligned boolean values")
    if endpoints is not None:
        if len(endpoints) != len(splits) or not np.isfinite(endpoints).all():
            raise ValueError("EDA endpoint count or values differ")
        endpoints = [float(v) for v in endpoints]
    records = []
    for fold, (train, test) in enumerate(splits, 1):
        train, test = np.asarray(train), np.asarray(test)
        assert_group_isolation(train, test, groups)
        fit = train[mask[train]]
        if not len(fit):
            raise ValueError("EDA has empty eligible TRAIN")
        record = {"fold": fold, "train": train.tolist(), "test": test.tolist(),
                  "eligible_train": fit.tolist()}
        if endpoints is not None:
            labels = (y.iloc[fit].to_numpy(float) >= endpoints[fold - 1]).astype(int)
            if len(np.unique(labels)) != 2:
                raise ValueError("EDA eligible TRAIN contains only one class")
            record["label_threshold_ppm"] = endpoints[fold - 1]
        records.append(record)
    identity = {"strategy": strategy, "folds": records,
                "row_index": list(map(str, x.index)), "groups": groups.astype(str).tolist(),
                "eligibility": mask.tolist()}
    return {"schema_version": 1, "fold_count": len(records),
            "identity_sha256": canonical_json_hash(identity),
            "scope": "outer_train_descriptive_only", "fit_performed": False}
