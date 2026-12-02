"""Versioned phase-6 development design, separate from frozen phase-5 config."""
from __future__ import annotations

from dataclasses import asdict, dataclass

from lithiumscope.model_1.fine_tuning.configuration.policy import load_policy

EFFECTIVE_CONFIG = load_policy()

SOURCE_RUN = EFFECTIVE_CONFIG["references"]["source_run"]
DIAGNOSIS = EFFECTIVE_CONFIG["references"]["diagnosis"]
FAMILIES = ("random_forest", "hist_gradient_boosting", "catboost")


@dataclass(frozen=True)
class RefinementPolicy:
    version: str = "m1_spatial_local_v1"
    outer_folds: int = 5
    inner_folds: int = 5
    seed: int = 42
    trials_per_outer_fold: int = 16
    linear_radius_fraction: float = .25
    log_factor: float = 2.
    tail_quantile: float = .90
    rmse_weight: float = .65
    tail_mae_weight: float = .25
    mae_weight: float = .10
    baseline_floor_ppm: float = 1.
    startup_trials: int = 4
    warmup_folds: int = 2

    def contract(self):
        return {**asdict(self), "families": list(FAMILIES),
                "source_run": SOURCE_RUN, "diagnosis": DIAGNOSIS,
                "max_inner_fits": len(FAMILIES) * self.outer_folds * self.inner_folds * self.trials_per_outer_fold,
                "max_outer_fits": len(FAMILIES) * self.outer_folds,
                "scope": "retrospective_spatial_development",
                "independent_holdout": False, "promotion": False,
                "academic_protocol_separate": True,
                "execution_authorized": False}


POLICY = RefinementPolicy(**EFFECTIVE_CONFIG["spatial"],
                          **{k: v for k, v in EFFECTIVE_CONFIG["search_spaces"].items() if k != "profile"},
                          **EFFECTIVE_CONFIG["objective"], **EFFECTIVE_CONFIG["pruning"])
