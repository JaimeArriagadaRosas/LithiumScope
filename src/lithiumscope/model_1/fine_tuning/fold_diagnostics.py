"""Descriptive spatial error attribution; never select or fit on outer TEST."""
from __future__ import annotations

import numpy as np
import pandas as pd


def fold_support(reference):
    rows = []
    for fold in sorted(reference.outer_fold.unique()):
        test = reference.outer_fold.eq(fold)
        for scope, part in (("test", reference[test]), ("train", reference[~test])):
            y = part.Li_icpms_real
            rows.append({"fold": fold, "scope": scope, "n": len(y),
                         "groups": part.spatial_group.nunique(), "mean_ppm": y.mean(),
                         "median_ppm": y.median(), "std_ppm": y.std(ddof=0),
                         "q90_ppm": y.quantile(.90), "q99_ppm": y.quantile(.99),
                         "max_ppm": y.max(), "above_40": int(y.gt(40).sum()),
                         "above_696": int(y.gt(696).sum())})
    return pd.DataFrame(rows)


def metrics(part, total):
    y = part.Li_icpms_real
    error = part.Li_icpms_predicted - y
    squared = error ** 2
    sse = float(squared.sum())
    tss = float(((y - y.mean()) ** 2).sum())
    return {"n": len(part), "rmse": float(np.sqrt(squared.mean())),
            "mae": float(error.abs().mean()), "r2": 1 - sse / tss if tss else np.nan,
            "bias_pred_minus_truth": float(error.mean()), "sse": sse,
            "share_total_sse": sse / total if total else 0.,
            "top_1_sse_share": float(squared.nlargest(1).sum()) / sse if sse else 0.,
            "top_5_sse_share": float(squared.nlargest(5).sum()) / sse if sse else 0.,
            "top_10_sse_share": float(squared.nlargest(10).sum()) / sse if sse else 0.}


def error_tables(tables):
    folds, groups, sources, tails, worst, summary = [], [], [], [], [], []
    for name, frame in tables.items():
        data = frame.copy()
        data["error"] = data.Li_icpms_predicted - data.Li_icpms_real
        data["squared_error"] = data.error ** 2
        total = float(data.squared_error.sum())
        for fold, part in data.groupby("outer_fold", sort=True):
            key = {"variant_id": name, "fold": fold}
            folds.append({**key, **metrics(part, total)})
            columns = ["row_index", "spatial_group", "Li_icpms_real", "Li_icpms_predicted", "error", "squared_error"]
            columns += [c for c in ("source_row_id", "source_dataset") if c in part]
            worst.append(part.nlargest(20, "squared_error")[columns].assign(**key))
            for group, block in part.groupby("spatial_group", sort=True):
                groups.append({**key, "spatial_group": group, **metrics(block, total)})
            if "source_dataset" in part:
                for source, block in part.groupby("source_dataset", dropna=False):
                    sources.append({**key, "source_dataset": source, **metrics(block, total)})
            for scope, mask in (("ordinary_le_40", part.Li_icpms_real.le(40)),
                                ("tail_gt_40", part.Li_icpms_real.gt(40)),
                                ("extreme_gt_696", part.Li_icpms_real.gt(696))):
                if mask.any():
                    tails.append({**key, "scope": scope, **metrics(part[mask], total)})
        per_fold = [row for row in folds if row["variant_id"] == name]
        summary.append({"variant_id": name, **metrics(data, total),
                        "rmse_mean": np.mean([row["rmse"] for row in per_fold]),
                        "r2_mean": np.mean([row["r2"] for row in per_fold])})
    return {"fold_metrics": pd.DataFrame(folds), "group_errors": pd.DataFrame(groups),
            "source_errors": pd.DataFrame(sources), "tail_errors": pd.DataFrame(tails),
            "worst_rows": pd.concat(worst, ignore_index=True), "summary": pd.DataFrame(summary)}


def feature_shift(reference, snapshot):
    features = pd.DataFrame(snapshot["values"], columns=snapshot["columns"], index=reference.index)
    rows = []
    for fold in sorted(reference.outer_fold.unique()):
        mask = reference.outer_fold.eq(fold)
        for name in features:
            train, test = features.loc[~mask, name], features.loc[mask, name]
            record = {"fold": fold, "feature": name, "train_missing_fraction": train.isna().mean(),
                      "test_missing_fraction": test.isna().mean()}
            if name in snapshot["numeric"]:
                train, test = pd.to_numeric(train, errors="raise"), pd.to_numeric(test, errors="raise")
                record.update(kind="numeric", train_median=train.median(), test_median=test.median(),
                              train_min=train.min(), train_max=train.max(), test_min=test.min(), test_max=test.max(),
                              test_outside_train_range=int((test.lt(train.min()) | test.gt(train.max())).sum()))
            else:
                record.update(kind="categorical", train_unique=train.nunique(), test_unique=test.nunique(),
                              test_unseen=int((test.notna() & ~test.isin(train.dropna())).sum()))
            rows.append(record)
    return pd.DataFrame(rows)
