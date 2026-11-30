"""OOF metrics and paired comparisons; extra rows never enter primary scores."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from .paired_plan import ARMS, PARAMETERS


def scores(frame):
    y, pred = frame.actual.to_numpy(float), frame.predicted.to_numpy(float)
    if not len(y) or not np.isfinite(y).all() or not np.isfinite(pred).all():
        raise ValueError("Empty or nonfinite prediction evidence")
    error = pred - y
    high = y >= 100
    return {"rows": len(y), "rmse": float(np.sqrt(mean_squared_error(y, pred))),
            "mae": float(mean_absolute_error(y, pred)),
            "r2": float(r2_score(y, pred)) if len(y) > 1 and np.ptp(y) > 0 else None,
            "bias": float(error.mean()), "high_li_rows": int(high.sum()),
            "high_li_mae": float(np.abs(error[high]).mean()) if high.any() else None,
            "negative_predictions": int((pred < 0).sum()),
            "outside_numeric_range_rows": int(frame.outside_numeric_range.gt(0).sum()),
            "unseen_category_rows": int(frame.unseen_categories.gt(0).sum()),
            "unsupported_numeric_rows": int(frame.unsupported_numeric_features.gt(0).sum())}


def summarize(predictions, plan):
    primary = predictions.loc[predictions.evaluation.eq("common")]
    extra = predictions.loc[predictions.evaluation.eq("extra_reserved")]
    expected = {(f["fold"], i) for f in plan["partitions"] for i in f["common_test"]}
    expected_extra = {(f["fold"], i) for f in plan["partitions"] for i in f["analytical_extra_reserved"]}
    if set(predictions.evaluation) - {"common", "extra_reserved"}:
        raise ValueError("Unexpected evaluation scope")
    if len(primary) != len(expected) * len(ARMS) * len(PARAMETERS):
        raise ValueError("Incomplete common OOF evidence")
    if len(extra) != len(expected_extra) * len(PARAMETERS):
        raise ValueError("Incomplete extra reserved evidence")
    summary, fold_rows, group_rows, comparisons = [], [], [], []
    for algorithm in PARAMETERS:
        baseline = None
        previous = None
        for arm in ARMS:
            rows = primary.loc[primary.algorithm.eq(algorithm) & primary.arm.eq(arm)]
            if set(zip(rows.fold, rows.row_id)) != expected or len(rows) != len(expected):
                raise ValueError("Missing or duplicated OOF row")
            aligned = rows.sort_values(["fold", "row_id"]).reset_index(drop=True)
            fold_metrics = []
            for fold, subset in aligned.groupby("fold"):
                metric = scores(subset)
                fold_metrics.append(metric["rmse"])
                fold_rows.append({"algorithm": algorithm, "arm": arm, "fold": int(fold), **metric})
            for group, subset in aligned.groupby("group"):
                group_rows.append({"algorithm": algorithm, "arm": arm, "group": group, **scores(subset)})
            metric = scores(aligned)
            metric["mean_fold_rmse"] = float(np.mean(fold_metrics))
            summary.append({"algorithm": algorithm, "arm": arm, **metric})
            if baseline is None:
                baseline = aligned
            if not aligned[["fold", "row_id", "actual", "group"]].equals(baseline[["fold", "row_id", "actual", "group"]]):
                raise ValueError("OOF truths or grouping differ between treatments")
            if previous is not None:
                for label, reference in (("incremental", previous), ("vs_frozen", baseline)):
                    before, after = scores(reference), metric
                    comparisons.append({"algorithm": algorithm, "arm": arm,
                        "reference_arm": reference.arm.iloc[0], "comparison": label,
                        "delta_rmse": after["rmse"] - before["rmse"],
                        "delta_mae": after["mae"] - before["mae"],
                        "delta_r2": None if before["r2"] is None else after["r2"] - before["r2"],
                        "rows_absolute_error_improved": int(
                            (np.abs(aligned.predicted - aligned.actual) <
                             np.abs(reference.predicted - reference.actual)).sum())})
            previous = aligned
        subset = extra.loc[extra.algorithm.eq(algorithm)]
        if (not subset.arm.eq("D_analytical").all() or len(subset) != len(expected_extra)
                or set(zip(subset.fold, subset.row_id)) != expected_extra):
            raise ValueError("Extra reserved rows differ")
    return tuple(pd.DataFrame(rows) for rows in (summary, fold_rows, group_rows, comparisons))
