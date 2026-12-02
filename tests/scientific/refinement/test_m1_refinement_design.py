import numpy as np
import pytest

from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY
from lithiumscope.model_1.fine_tuning.execution.objective import inner_score
from lithiumscope.model_1.fine_tuning.execution.search_space import local_space
from lithiumscope.model_1.training.algorithms.random_forest import optuna_space


class RecordingTrial:
    def __init__(self, center):
        self.center = center
        self.bounds = {}

    def suggest_int(self, name, low, high, **kwargs):
        self.bounds[name] = (low, high)
        assert low <= self.center[name] <= high
        return self.center[name]

    suggest_float = suggest_int

    def suggest_categorical(self, name, choices):
        assert self.center[name] in choices
        return self.center[name]


def test_local_space_contains_fold_center_and_narrows_original():
    center = {"n_estimators": 350, "max_depth": 12, "min_samples_split": 4,
              "min_samples_leaf": 2, "max_features": "sqrt", "treatment_policy": "nonnegative"}
    trial = RecordingTrial(center)
    assert local_space("random_forest", optuna_space, center)(trial) == center
    assert trial.bounds["max_depth"] == (7, 17)
    assert trial.bounds["n_estimators"][1] - trial.bounds["n_estimators"][0] < 550
    with pytest.raises(ValueError, match="out of bounds"):
        local_space("random_forest", optuna_space, {**center, "max_depth": 100})(trial)


def test_inner_score_uses_only_train_threshold_and_baseline():
    train = [1., 2., 3., 4.]
    valid = [2., 3., 100.]
    perfect = inner_score(train, valid, valid)
    bad = inner_score(train, valid, [2., 3., 4.])
    assert perfect["score"] == 0.
    assert bad["score"] > 0.
    assert bad["train_q90_ppm"] == pytest.approx(np.quantile(train, .9))
    assert bad["tail_n"] == 1
    assert inner_score(train, [1., 2.], [1., 2.])["tail_mae_ratio"] is None
    with pytest.raises(ValueError):
        inner_score(train, valid, [0., 0., -1.])


def test_policy_budget_and_no_execution_authorization():
    contract = POLICY.contract()
    assert contract["max_inner_fits"] == 1200
    assert contract["max_outer_fits"] == 15
    assert contract["execution_authorized"] is False
    assert contract["promotion"] is False
