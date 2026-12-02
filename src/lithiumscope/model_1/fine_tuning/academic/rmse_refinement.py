"""Final bounded RMSE study on the verified refined control (development only)."""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np

STRATEGIES = {
    "xgboost__rmse_identity": ["reg:squarederror", "nonnegative"],
    "xgboost__rmse_sqrt": ["reg:squarederror", "rmse_sqrt"],
    "xgboost__rmse_log1p": ["reg:squarederror", "rmse_log1p"],
    "xgboost__rmse_gamma": ["reg:gamma", "nonnegative"],
    "xgboost__rmse_tweedie": ["reg:tweedie", "nonnegative"],
}
TRIALS = 16


def validate_rmse_policy(value):
    keys = {"weighting_run", "weighting_signature", "run_sha256", "comparison_sha256",
            "spatial_sha256", "trials_per_arm", "strategies"}
    if not isinstance(value, dict) or set(value) != keys:
        raise ValueError("Invalid RMSE refinement policy")
    run = value["weighting_run"]
    if not isinstance(run, str) or not run.startswith("training_") or not run.replace("_", "").isalnum():
        raise ValueError("Invalid weighting run identity")
    for key in ("weighting_signature", "run_sha256", "comparison_sha256", "spatial_sha256"):
        digest = value[key]
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("Invalid weighting evidence hash")
    if type(value["trials_per_arm"]) is not int or value["trials_per_arm"] != TRIALS:
        raise ValueError("Unreviewed RMSE budget")
    if value["strategies"] != STRATEGIES:
        raise ValueError("Unreviewed RMSE strategies")
    return value


def load_rmse_refinement(control):
    """Reuse sealed same-fold control centers; bind the completed negative experiment."""
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader

    policy = validate_rmse_policy(control["rmse_refinement"])
    reader = Reader(PROJECT_ROOT)
    folder = reader.root / "results/model_1/runs" / policy["weighting_run"]
    record = reader.json(folder / "run.json", policy["run_sha256"])
    summary = record["summary"]
    if (record["state"] != "completed" or record["run_id"] != policy["weighting_run"]
            or record["model_group"] != "model_1" or record.get("active_process") is not None
            or summary["training_signature"] != policy["weighting_signature"]
            or summary["dataset_sha256"] != control["source_sha256"]
            or summary["refinement_source"] != control["source_run"]
            or summary["weighting_control_run"] != control["source_run"]
            or summary["failed_algorithms"] or summary["release_gate_pass"] is not False
            or summary["reduced_training"]["identity"]["rows"] != 3263
            or summary["reduced_training"]["selected_treatment"] != "trim_only"
            or summary["reduced_training"]["fits_this_run"] != 0):
        raise ValueError("Reviewed weighting experiment differs")
    comparison = reader.csv(folder / "tables/weighting_comparison.csv", policy["comparison_sha256"])
    expected = {"control_refined", *control["tail_refinement"]["strategies"]}
    if len(comparison) != len(expected) or set(comparison.variant_id) != expected:
        raise ValueError("Incomplete weighting comparison")
    table = comparison.set_index("variant_id")
    for variant in expected:
        rows = [r for r in summary["weighting_comparison"] if r["variant_id"] == variant]
        if len(rows) != 1 or rows[0]["eligible_for_comparison"] is not True:
            raise ValueError("Weighting comparison evidence unavailable")
        row = rows[0]
        if row["state"] != ("reused" if variant == "control_refined" else "completed"):
            raise ValueError("Weighting candidate incomplete")
        for metric in ("rmse_mean", "mae_mean", "r2_mean", "tail_rmse", "tail_bias", "body_rmse"):
            if not np.isclose(table.loc[variant, metric], row[metric], rtol=0, atol=1e-8):
                raise ValueError("Weighting CSV and manifest differ")
        if variant != "control_refined" and row["rmse_mean"] < control["control_metrics"]["rmse"]:
            raise ValueError("Weighting outcome requires a different reviewed decision")
    for metric, value in control["control_metrics"].items():
        if not np.isclose(table.loc["control_refined", metric + "_mean"], value, rtol=0, atol=1e-8):
            raise ValueError("Weighting control metrics differ")
    spatial = reader.json(folder / "manifests/reduced_spatial_comparison.json", policy["spatial_sha256"])
    if spatial["independent_holdout"] is not False or not spatial["paired_release_available"]:
        raise ValueError("Weighting spatial comparison differs")
    for name in ("fine_tuning/academic/rmse_refinement.py", "fine_tuning/diagnostics/rmse_diagnostics.py",
                 "training/preprocessing/treatment_policy.py", "training/execution/cv_runner.py",
                 "training/competition.py", "training/algorithms/xgboost.py"):
        reader.checked(reader.root / "src/lithiumscope/model_1" / name)
    reader.verify()
    return {**control, "families": {"xgboost": policy["trials_per_arm"]},
            "inputs": {**control["inputs"], **reader.hashes},
            "weighting_spatial_reference": spatial["candidate"],
            "independent_holdout": False}


def rmse_candidate_space(base, settings, variant, fold):
    """Independent Optuna study per arm and outer fold; score in original ppm."""
    from lithiumscope.model_1.fine_tuning.execution.search_space import LocalTrial

    if variant == "xgboost__academic_domain" and settings.get("domain_refinement"):
        variant = "xgboost__rmse_identity"
    objective, treatment = settings["rmse_refinement"]["strategies"][variant]
    center = settings["centers"]["xgboost"][str(fold)]
    radius = SimpleNamespace(linear_radius_fraction=settings["linear_radius_fraction"],
                             log_factor=settings["log_factor"])

    def space(trial):
        proxy = LocalTrial(trial, center, radius)
        params = base(proxy)
        # Regularization is deliberately reopened: objective/target scales differ.
        params.update(
            min_child_weight=trial.suggest_float("min_child_weight", 0.1, 20.0, log=True),
            gamma=trial.suggest_float("gamma", 0.0, 5.0),
            reg_alpha=trial.suggest_float("reg_alpha", 0.0, 5.0),
            reg_lambda=trial.suggest_float("reg_lambda", 0.1, 30.0, log=True),
            objective=trial.suggest_categorical("objective", [objective]),
            treatment_policy=trial.suggest_categorical("treatment_policy", [treatment]),
        )
        if objective == "reg:tweedie":
            params["tweedie_variance_power"] = trial.suggest_float("tweedie_variance_power", 1.1, 1.9)
        return params

    return space
