"""Narrow original Optuna ranges around same-outer-fold TRAIN-only centers."""
from __future__ import annotations

import math
from numbers import Real

from lithiumscope.model_1.fine_tuning.contracts import POLICY, EFFECTIVE_CONFIG
from lithiumscope.model_1.training.preprocessing.treatment_policy import OPTIONS


class LocalTrial:
    def __init__(self, trial, center, policy=POLICY):
        self.trial = trial
        self.center = center
        self.policy = policy
        self.seen = set()

    def _center(self, name):
        if name not in self.center:
            raise ValueError(f"Missing historical parameter: {name}")
        self.seen.add(name)
        return self.center[name]

    def _numeric(self, name, low, high, log):
        center = self._center(name)
        if isinstance(center, bool) or not isinstance(center, Real) or not math.isfinite(center) or not low <= center <= high:
            raise ValueError(f"Historical parameter out of bounds: {name}")
        if log:
            return max(low, center / self.policy.log_factor), min(high, center * self.policy.log_factor)
        radius = (high - low) * self.policy.linear_radius_fraction
        return max(low, center - radius), min(high, center + radius)

    def suggest_int(self, name, low, high, *, step=1, log=False):
        a, b = self._numeric(name, low, high, log)
        center = self.center[name]
        if int(center) != center or (center - low) % step:
            raise ValueError(f"Invalid historical integer: {name}")
        a = low + math.ceil((a - low) / step) * step
        b = low + math.floor((b - low) / step) * step
        return self.trial.suggest_int(name, a, b, step=step, log=log)

    def suggest_float(self, name, low, high, *, step=None, log=False):
        a, b = self._numeric(name, low, high, log)
        if step is not None:
            raise ValueError("Stepped floats require a declared grid policy")
        return self.trial.suggest_float(name, a, b, log=log)

    def suggest_categorical(self, name, choices):
        if self._center(name) not in choices:
            raise ValueError(f"Historical categorical value not supported: {name}")
        return self.trial.suggest_categorical(name, choices)


def configured_space(algorithm, base):
    """Reuse original algorithm ranges and consume the reviewed treatment list."""
    choices = EFFECTIVE_CONFIG["treatments"][algorithm]
    if not choices or not set(choices) <= set(OPTIONS[algorithm]):
        raise ValueError("Unsupported treatment in fine-tuning configuration")

    def space(trial):
        return {**base(trial), "treatment_policy": trial.suggest_categorical("treatment_policy", choices)}

    return space


def local_space(algorithm, base, center, policy=POLICY):
    original = configured_space(algorithm, base)

    def space(trial):
        proxy = LocalTrial(trial, center, policy)
        params = original(proxy)
        if proxy.seen != set(center):
            raise ValueError("Historical parameters do not match the original space")
        return params

    return space


def candidate_space(algorithm, base, settings, fold):
    """Same-fold centers plus extra XGB regularization, selected on inner TRAIN only."""
    from types import SimpleNamespace
    center = settings["centers"][algorithm][str(fold)]
    radius = SimpleNamespace(linear_radius_fraction=settings["linear_radius_fraction"],
                             log_factor=settings["log_factor"])

    def space(trial):
        proxy = LocalTrial(trial, center, radius)
        params = base(proxy)
        if proxy.seen != set(center) - {"treatment_policy"}:
            raise ValueError("Candidate parameter identity differs")
        if algorithm == "xgboost":
            params.update(min_child_weight=trial.suggest_float("min_child_weight", 0.5, 20., log=True),
                          gamma=trial.suggest_float("gamma", 0., 5.),
                          reg_alpha=trial.suggest_float("reg_alpha", 0., 5.),
                          reg_lambda=trial.suggest_float("reg_lambda", 0.1, 30., log=True))
        return {**params, "treatment_policy": trial.suggest_categorical("treatment_policy", ["nonnegative"])}
    return space


def weighted_candidate_space(settings, variant, fold):
    """Freeze same-fold refined hyperparameters; exhaust only the three weight choices."""
    center = settings["centers"]["xgboost"][str(fold)]
    choices = settings["tail_refinement"]["strategies"][variant]
    grid = {name: [value] for name, value in center.items() if name != "treatment_policy"}
    grid["treatment_policy"] = list(choices)

    def space(trial):
        return {name: trial.suggest_categorical(name, values) for name, values in grid.items()}

    space.exhaustive_grid = grid
    return space


def record_weight_comparison(prepared, config, context, results, failed):
    """Report the verified control and both experimental arms without repeating A."""
    import numpy as np
    import pandas as pd
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.reference import Reader
    from lithiumscope.results.atomic_exports import write_table

    ref = config["candidate_refinement"]
    folder = PROJECT_ROOT / "results/model_1/runs" / ref["source_run"] / "tables"
    reader = Reader(PROJECT_ROOT)
    old = reader.csv(folder / "oof_predictions_xgboost__identity.csv",
                     ref["evidence"]["oof_predictions_xgboost__identity.csv"]).sort_values("row_position")
    truth = prepared.y.to_numpy(float)
    tail = truth > 40
    rows = []

    def row(variant, metrics, prediction, state):
        residual = np.asarray(prediction, float) - truth
        return {"variant_id": variant, "state": state,
                **{f"{k}_mean": float(metrics[k]) for k in ("rmse", "mae", "r2")},
                "tail_rmse": float(np.sqrt(np.mean(residual[tail]**2))),
                "tail_bias": float(np.mean(residual[tail])),
                "body_rmse": float(np.sqrt(np.mean(residual[~tail]**2))),
                "improves_control_rmse": bool(metrics["rmse"] < ref["control_metrics"]["rmse"]),
                "academic_target_met": bool(metrics["rmse"] <= config["reduced_training"]["academic_rmse_target"]
                    and metrics["r2"] >= config["reduced_training"]["academic_r2_target"])}

    rows.append(row("control_refined", ref["control_metrics"], old.Li_icpms_predicted, "reused"))
    for variant in ref["tail_refinement"]["strategies"]:
        if variant in results and variant not in failed:
            result, _ = results[variant]
            rows.append(row(variant, result.fold_table[["rmse", "mae", "r2"]].mean(), result.predictions, "completed"))
        else:
            rows.append({"variant_id": variant, "state": "failed"})
    table = pd.DataFrame(rows)
    write_table(context.tables / "weighting_comparison.csv", table)
    print("\nComparación contra el XGBoost refinado (control reutilizado):")
    print(table.to_string(index=False))
    context.tracker.attach_summary(weighting_comparison=table.replace({np.nan: None}).to_dict("records"),
                                   weighting_control_run=ref["source_run"])
