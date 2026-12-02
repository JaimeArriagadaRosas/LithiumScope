"""Fold-local, dimensionless objective for inner validation only."""
from __future__ import annotations

import numpy as np

from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY


def inner_score(train_y, valid_y, prediction, policy=POLICY):
    train, y, p = [np.asarray(v, dtype=float) for v in (train_y, valid_y, prediction)]
    if (train.ndim != 1 or y.ndim != 1 or p.shape != y.shape or not len(train) or not len(y)
            or not all(np.isfinite(v).all() and (v >= 0).all() for v in (train, y, p))):
        raise ValueError("Inner objective requires aligned finite nonnegative targets and predictions")
    threshold = float(np.quantile(train, policy.tail_quantile))
    center = float(np.median(train))
    error = np.abs(y - p)
    baseline = np.abs(y - center)
    tail = y >= threshold
    floor = policy.baseline_floor_ppm
    with np.errstate(over="ignore", invalid="ignore"):
        squared_error = error ** 2
        squared_baseline = baseline ** 2
    if not np.isfinite(squared_error).all() or not np.isfinite(squared_baseline).all():
        raise ValueError("Nonfinite inner squared error")
    rmse = float(np.sqrt(np.mean(squared_error)))
    mae = float(error.mean())
    rmse_ratio = rmse / max(floor, float(np.sqrt(np.mean(squared_baseline))))
    mae_ratio = mae / max(floor, float(baseline.mean()))
    tail_ratio = (float(error[tail].mean()) / max(floor, float(baseline[tail].mean()))
                  if tail.any() else None)
    weight = policy.rmse_weight + policy.mae_weight
    score = policy.rmse_weight * rmse_ratio + policy.mae_weight * mae_ratio
    if tail_ratio is not None:
        score += policy.tail_mae_weight * tail_ratio
        weight += policy.tail_mae_weight
    if not all(np.isfinite(v) for v in (score, rmse, mae, rmse_ratio, mae_ratio)) or (
            tail_ratio is not None and not np.isfinite(tail_ratio)):
        raise ValueError("Nonfinite inner objective")
    return {"score": score / weight, "rmse": rmse, "mae": mae,
            "train_q90_ppm": threshold, "train_median_ppm": center,
            "tail_n": int(tail.sum()), "tail_mae_ratio": tail_ratio,
            "rmse_ratio": rmse_ratio, "mae_ratio": mae_ratio}
