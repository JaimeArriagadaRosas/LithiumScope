"""Validate the effective phase-6 policy without provisioning or fitting."""
from __future__ import annotations

from math import isclose, isfinite
from pathlib import Path

import yaml

from lithiumscope.core.paths import CONFIG_DIR

NAME = "model_1_fine_tuning.yaml"
APPROVED = {
    "schema_version": 1,
    "spatial": {
        "version": "m1_spatial_local_v1",
        "outer_folds": 5,
        "inner_folds": 5,
        "seed": 42,
        "trials_per_outer_fold": 16
    },
    "search_spaces": {
        "profile": "refinement_v1",
        "linear_radius_fraction": 0.25,
        "log_factor": 2.0
    },
    "objective": {
        "tail_quantile": 0.9,
        "rmse_weight": 0.65,
        "tail_mae_weight": 0.25,
        "mae_weight": 0.1,
        "baseline_floor_ppm": 1.0
    },
    "pruning": {
        "startup_trials": 4,
        "warmup_folds": 2
    },
    "academic": {
        "outer_folds": 5,
        "inner_folds": 5,
        "seed": 42,
        "trials_per_fold": 16,
        "startup_trials": 4,
        "warmup_folds": 2
    },
    "treatments": {
        "random_forest": [
            "nonnegative",
            "rare_group_sqrt"
        ],
        "hist_gradient_boosting": [
            "nonnegative",
            "rare_group_sqrt",
            "bounded_log",
            "rare_group_bounded_log"
        ],
        "catboost": [
            "nonnegative",
            "rare_group_nonnegative",
            "rare_group_no_coordinates"
        ]
    },
    "extrapolation": {
        "alphas": [
            1,
            10,
            100
        ],
        "targets": [
            "identity",
            "log1p"
        ],
        "role": "experimental_only"
    },
    "robustness": {
        "seeds": [
            42,
            43,
            44
        ],
        "reproduction_tolerance": 1e-8
    },
    "references": {
        "source_run": "training_20261128_113054_m0300_84bb154a",
        "diagnosis": "diagnosis_20261128T181658Z_b30f7f5e"
    }
}


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate keys rather than silently overriding a policy."""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ValueError("Duplicate fine-tuning configuration key")
        return result


def _check_shape(value, expected, location):
    if isinstance(expected, dict):
        if not isinstance(value, dict) or set(value) != set(expected):
            raise ValueError(f"Missing or unknown fine-tuning keys: {location}")
        for key in expected:
            _check_shape(value[key], expected[key], f"{location}.{key}")
    elif isinstance(expected, list):
        if not isinstance(value, list) or not value:
            raise ValueError(f"Invalid fine-tuning list: {location}")
    elif type(expected) is int:
        if type(value) is not int:
            raise ValueError(f"Expected integer: {location}")
    elif isinstance(expected, float):
        if type(value) not in (int, float) or not isfinite(value):
            raise ValueError(f"Expected finite number: {location}")
    elif type(value) is not type(expected):
        raise ValueError(f"Invalid type: {location}")


def validate_policy(value):
    _check_shape(value, APPROVED, NAME)
    # This identity continues to depend on frozen phase-5/academic partitions,
    # the established search-space definitions and the sealed robustness suite.
    for section in ("references", "treatments", "extrapolation", "robustness"):
        if value[section] != APPROVED[section]:
            raise ValueError(f"Changing {section} requires a reviewed new scientific identity")
    if value["schema_version"] != 1:
        raise ValueError("Unsupported fine-tuning configuration schema")
    spatial, academic = value["spatial"], value["academic"]
    for current, expected in ((spatial, APPROVED["spatial"]), (academic, APPROVED["academic"])):
        for key in ("outer_folds", "inner_folds", "seed"):
            if current[key] != expected[key]:
                raise ValueError(f"Frozen partition contract differs: {key}")
    if spatial["version"] != APPROVED["spatial"]["version"]:
        raise ValueError("Unknown spatial refinement version")
    for budget in (spatial["trials_per_outer_fold"], academic["trials_per_fold"]):
        if not 1 <= budget <= 100:
            raise ValueError("Invalid bounded trial budget")
    space = value["search_spaces"]
    if space["profile"] != "refinement_v1" or not 0 < space["linear_radius_fraction"] <= 1 or space["log_factor"] < 1:
        raise ValueError("Invalid local search radius")
    obj = value["objective"]
    weights = [obj[k] for k in ("rmse_weight", "tail_mae_weight", "mae_weight")]
    if (not all(0 < v <= 1 for v in weights) or not isclose(sum(weights), 1., abs_tol=1e-12)
            or not 0 < obj["tail_quantile"] < 1 or obj["baseline_floor_ppm"] <= 0):
        raise ValueError("Invalid TRAIN-only objective")
    for pruning, budget, folds in ((value["pruning"], spatial["trials_per_outer_fold"], spatial["inner_folds"]),
                                   (academic, academic["trials_per_fold"], academic["inner_folds"])):
        if not 1 <= pruning["startup_trials"] <= budget or not 1 <= pruning["warmup_folds"] <= folds:
            raise ValueError("Invalid pruning contract")
    return value


def load_policy(path=None):
    path = Path(path) if path is not None else CONFIG_DIR / NAME
    if not path.is_file() or path.is_symlink():
        raise FileNotFoundError(f"Fine-tuning configuration missing or linked: {path}")
    try:
        payload = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid fine-tuning YAML: {path.name}") from exc
    return validate_policy(payload)
