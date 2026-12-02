"""TRAIN-only weighting preserves rows and forwards weights to the estimator."""
import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyRegressor
from sklearn.pipeline import Pipeline

from lithiumscope.model_1.training.preprocessing.treatment_policy import (
    OPTIONS, WEIGHTED, TreatedRegressor, concentration_weights, treatment_pipeline,
)


@pytest.mark.parametrize("policy", sorted(WEIGHTED))
def test_weighting_is_bounded_and_passed_to_estimator(policy):
    x = pd.DataFrame({"feature": np.arange(10)}, index=np.arange(100, 110))
    y = pd.Series([5, 8, 12, 13, 15, 18, 24, 42, 75, 110], index=x.index)
    groups = pd.Series(["a"] * len(y), index=x.index)
    weights, report = concentration_weights(y, policy)
    assert len(weights) == len(y)
    assert weights.mean() == pytest.approx(1.)
    assert weights.min() > 0
    assert weights.max() / weights.min() <= 4. + 1e-10
    assert sum(report["band_counts"]) == len(y)
    assert report["effective_n"] <= len(y) + 1e-10
    assert weights[-1] > weights[3]
    estimator = TreatedRegressor(Pipeline([("model", DummyRegressor())]), policy, 42)
    estimator.fit(x, y, groups=groups)
    expected = np.average(y, weights=weights)
    np.testing.assert_allclose(estimator.predict(x), expected)
    assert estimator.treatment_evidence_["fit_rows"] == len(y)
    assert estimator.treatment_evidence_["copied_train_row_ids"] == []
    assert estimator.treatment_evidence_["sample_weights"] == report
    assert all(policy not in choices for choices in OPTIONS.values())
    with pytest.raises(ValueError, match="not allowed"):
        treatment_pipeline(None, None, "hist_gradient_boosting", policy, 42)


def test_adaptive_frequency_uses_only_passed_train_targets():
    a, _ = concentration_weights([10, 10, 10, 55], "weighted_frequency_50")
    b, _ = concentration_weights([10, 55, 55, 55], "weighted_frequency_50")
    assert a[-1] > a[0]
    assert b[-1] < b[0]


def test_exhaustive_grid_runs_each_choice_once():
    from sklearn.model_selection import KFold
    from lithiumscope.model_1.training.optimization.optimizer import optimize_with_optuna
    from lithiumscope.model_1.fine_tuning.execution.search_space import weighted_candidate_space
    variant = "xgboost__weighted_moderate"
    options = ["weighted_tail_15", "weighted_tail_20", "weighted_tail_30"]
    settings = {"centers": {"xgboost": {"1": {"treatment_policy": "nonnegative"}}},
                "tail_refinement": {"strategies": {variant: options}}}
    space = weighted_candidate_space(settings, variant, "1")
    seen = []

    def factory(params):
        seen.append(params["treatment_policy"])
        return DummyRegressor(strategy="mean")

    x = pd.DataFrame({"a": np.arange(12.)})
    y = pd.Series(np.arange(12.) + 1)
    best = optimize_with_optuna(factory, space, x, y, KFold(3), n_trials=3, pruning_enabled=False)
    assert best["treatment_policy"] in options
    assert sorted(seen) == sorted(options * 3)
