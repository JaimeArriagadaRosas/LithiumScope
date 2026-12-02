from copy import deepcopy

import pytest

from lithiumscope.model_1.fine_tuning.configuration.policy import APPROVED, load_policy, validate_policy
from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY, EFFECTIVE_CONFIG


def test_effective_policy_is_loaded_and_matches_baseline():
    assert load_policy() == EFFECTIVE_CONFIG == APPROVED
    assert POLICY.contract()["max_inner_fits"] == 1200


@pytest.mark.parametrize("section,key,value", [("spatial", "outer_folds", 4), ("objective", "rmse_weight", 0.9),
    ("pruning", "startup_trials", 200), ("academic", "trials_per_fold", 0), ("references", "source_run", "other")])
def test_reject_invalid_or_unreviewed_config(section, key, value):
    config = deepcopy(APPROVED)
    config[section][key] = value
    with pytest.raises(ValueError):
        validate_policy(config)


def test_duplicate_yaml_key_rejected(tmp_path):
    file = tmp_path / "policy.yaml"
    file.write_text("schema_version: 1\nschema_version: 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate"):
        load_policy(file)


def test_treatment_policy_is_consumed():
    from lithiumscope.model_1.fine_tuning.execution.search_space import configured_space

    class Trial:
        def suggest_categorical(self, name, options):
            assert name == "treatment_policy"
            assert options == EFFECTIVE_CONFIG["treatments"]["random_forest"]
            return options[-1]

    assert configured_space("random_forest", lambda _: {})(Trial()) == {
        "treatment_policy": "rare_group_sqrt"}


def test_candidate_space_reuses_train_only_center_and_adds_regularization():
    from optuna.trial import FixedTrial
    from lithiumscope.model_1.training.algorithms.xgboost import optuna_space
    from lithiumscope.model_1.fine_tuning.execution.search_space import candidate_space
    center = {"n_estimators": 400, "learning_rate": .05, "max_depth": 6,
              "subsample": .9, "colsample_bytree": .9, "treatment_policy": "nonnegative"}
    settings = {"centers": {"xgboost": {"1": center}}, "linear_radius_fraction": .35, "log_factor": 3.}
    params = {**center, "min_child_weight": 1., "gamma": 0., "reg_alpha": 0., "reg_lambda": 1.}
    assert candidate_space("xgboost", optuna_space, settings, "1")(FixedTrial(params)) == params


def test_candidate_policy_is_distinct_from_frozen_campaign():
    from lithiumscope.core.configuration.loading import load_config
    from lithiumscope.model_1.fine_tuning.configuration.policy import validate_candidate_policy
    config = load_config("model_1_fine_tuning")
    assert validate_candidate_policy(config["candidate"])["families"] == {"xgboost": 32, "hist_gradient_boosting": 20}
    assert load_policy() == APPROVED


def test_weighting_grid_only_changes_treatment():
    from optuna.trial import FixedTrial
    from lithiumscope.model_1.fine_tuning.execution.search_space import weighted_candidate_space
    center = {"max_depth": 4, "learning_rate": .05, "reg_lambda": 2., "treatment_policy": "nonnegative"}
    variant = "xgboost__weighted_moderate"
    choices = ["weighted_tail_15", "weighted_tail_20", "weighted_tail_30"]
    settings = {"centers": {"xgboost": {"1": center}},
                "tail_refinement": {"strategies": {variant: choices}}}
    space = weighted_candidate_space(settings, variant, "1")
    assert space.exhaustive_grid["treatment_policy"] == choices
    for choice in choices:
        expected = {**center, "treatment_policy": choice}
        assert space(FixedTrial(expected)) == expected
    assert center["treatment_policy"] == "nonnegative"


def test_tail_policy_preserves_historical_configuration():
    from lithiumscope.core.configuration.loading import load_config
    from lithiumscope.model_1.fine_tuning.configuration.policy import validate_tail_policy
    config = load_config("model_1_fine_tuning")
    tail = validate_tail_policy(config["candidate"]["tail_refinement"])
    assert len(tail["strategies"]) == 2
    assert all(len(choices) == 3 for choices in tail["strategies"].values())
    assert load_policy() == APPROVED


def test_rmse_policy_is_bounded_and_keeps_weighting_history():
    from lithiumscope.core.configuration.loading import load_config
    from lithiumscope.model_1.fine_tuning.academic.rmse_refinement import validate_rmse_policy, STRATEGIES
    from lithiumscope.model_1.fine_tuning.configuration.policy import validate_candidate_policy

    candidate = load_config("model_1_fine_tuning")["candidate"]
    validate_candidate_policy(candidate)
    policy = validate_rmse_policy(candidate["rmse_refinement"])
    assert policy["strategies"] == STRATEGIES
    assert policy["trials_per_arm"] * 5 * 6 * 5 == 2400
    assert "tail_refinement" in candidate
    for key, value in (("trials_per_arm", 17), ("strategies", {}), ("run_sha256", "bad")):
        with pytest.raises(ValueError):
            validate_rmse_policy({**policy, key: value})


@pytest.mark.parametrize("variant", ["identity", "sqrt", "log1p", "gamma", "tweedie"])
def test_rmse_space_reopens_parameters_and_seals_arm(variant):
    from optuna.trial import FixedTrial
    from lithiumscope.model_1.training.algorithms.xgboost import optuna_space
    from lithiumscope.model_1.fine_tuning.academic.rmse_refinement import STRATEGIES, rmse_candidate_space

    name = "xgboost__rmse_" + variant
    center = {"n_estimators": 400, "learning_rate": .05, "max_depth": 6,
              "subsample": .9, "colsample_bytree": .9, "treatment_policy": "nonnegative",
              "min_child_weight": 1., "gamma": 0., "reg_alpha": 0., "reg_lambda": 1.}
    settings = {"centers": {"xgboost": {"1": center, "final": {**center, "max_depth": 12}}},
                "linear_radius_fraction": .35, "log_factor": 3.,
                "rmse_refinement": {"strategies": STRATEGIES}}
    objective, treatment = STRATEGIES[name]
    params = {**center, "max_depth": 7, "min_child_weight": 2., "reg_lambda": 4.,
              "objective": objective, "treatment_policy": treatment}
    if variant == "tweedie":
        params["tweedie_variance_power"] = 1.5
    assert rmse_candidate_space(optuna_space, settings, name, "1")(FixedTrial(params)) == params
    assert center["max_depth"] == 6


def test_rmse_transforms_preserve_ppm_and_are_not_historical_options():
    import numpy as np
    from lithiumscope.model_1.training.preprocessing.treatment_policy import (
        OPTIONS, RMSE_TRANSFORMS, encode, decode,
    )

    y = np.array([5., 20., 100.])
    for name, policy in RMSE_TRANSFORMS.items():
        assert name not in OPTIONS["xgboost"]
        np.testing.assert_allclose(decode(encode(y, policy.target), policy, 20.)[0], y)
        assert not policy.resample and not policy.bounded


def test_rmse_residual_diagnostics_are_descriptive_and_complete():
    import numpy as np
    import pandas as pd
    from lithiumscope.model_1.fine_tuning.diagnostics.rmse_diagnostics import residual_tables

    x = pd.DataFrame({"a": [1., 2., 3., np.nan], "b": ["A", "A", "B", "B"]})
    groups, features, worst = residual_tables(x, [5., 10., 50., 60.], [5., 9., 40., 30.],
                                              [1, 1, 2, 2], ["a", "a", "b", "b"], [1, 2, 1, 2])
    for dim in ("source", "spatial_group", "outer_fold", "concentration_ppm"):
        part = groups.loc[groups.dimension.eq(dim)]
        assert part.n.sum() == 4
        assert part.sse_share.sum() == pytest.approx(1.)
    assert features.set_index("feature").loc["a", "missing"] == 1
    assert worst.iloc[0].row_index == "3"


def test_domain_policy_preserves_reference_range_and_history():
    from lithiumscope.core.configuration.loading import load_config
    from lithiumscope.model_1.fine_tuning.academic.domain_refinement import validate_domain_policy
    from lithiumscope.model_1.fine_tuning.configuration.policy import validate_candidate_policy

    candidate = load_config("model_1_fine_tuning")["candidate"]
    validate_candidate_policy(candidate)
    policy = validate_domain_policy(candidate["domain_refinement"])
    assert policy["domain_ppm"] == [6., 43.]
    assert policy["trials_per_fold"] * 6 * 5 == 480
    assert "rmse_refinement" in candidate and "tail_refinement" in candidate
    for key, value in (("domain_ppm", [6., 40.]), ("trials_per_fold", 17), ("run_sha256", "bad")):
        with pytest.raises(ValueError):
            validate_domain_policy({**policy, key: value})


def test_restricted_outer_folds_keep_original_membership():
    import numpy as np
    from lithiumscope.model_1.fine_tuning.academic.domain_refinement import restricted_splits, fold_ids

    folds = [(np.array([2, 3, 4, 5]), np.array([0, 1])),
             (np.array([0, 1, 4, 5]), np.array([2, 3])),
             (np.array([0, 1, 2, 3]), np.array([4, 5]))]
    keep = np.array([True, False, True, True, False, True])
    restricted = restricted_splits(folds, keep)
    np.testing.assert_array_equal(fold_ids(restricted, 4), fold_ids(folds, 6)[keep])
    for train, test in restricted:
        assert not np.intersect1d(train, test).size
    with pytest.raises(ValueError):
        restricted_splits(folds, np.array([True, True, False, False, True, True]))


def test_domain_metric_means_are_separate_from_global():
    import numpy as np
    from lithiumscope.model_1.fine_tuning.academic.domain_comparison import evaluate_predictions

    y = np.array([6., 10., 20., 30., 43.])
    p = np.array([6., 12., 20., 30., 43.])
    folds = [(np.array([2, 3, 4]), np.array([0, 1])),
             (np.array([0, 1]), np.array([2, 3, 4]))]
    table, summary = evaluate_predictions(y, folds, {"control": p},
                                         {"academic_rmse_target": 5.361, "academic_r2_target": .499})
    assert len(table) == 2 and summary.iloc[0].n_test_total == 5
    assert summary.iloc[0].rmse_mean == pytest.approx(np.sqrt(2)/2)
    assert summary.iloc[0].rmse_global == pytest.approx(np.sqrt(4/5))


def test_domain_search_is_xgboost_squared_loss_only():
    from optuna.trial import FixedTrial
    from lithiumscope.model_1.training.algorithms.xgboost import optuna_space
    from lithiumscope.model_1.fine_tuning.academic.rmse_refinement import STRATEGIES, rmse_candidate_space
    from lithiumscope.model_1.fine_tuning.academic.domain_refinement import VARIANT

    center = {"n_estimators": 400, "learning_rate": .05, "max_depth": 6,
              "subsample": .9, "colsample_bytree": .9, "treatment_policy": "nonnegative",
              "min_child_weight": 1., "gamma": 0., "reg_alpha": 0., "reg_lambda": 1.}
    settings = {"centers": {"xgboost": {"1": center}}, "linear_radius_fraction": .35,
                "log_factor": 3., "rmse_refinement": {"strategies": STRATEGIES},
                "domain_refinement": {"domain_ppm": [6., 43.]}}
    params = {**center, "objective": "reg:squarederror"}
    assert rmse_candidate_space(optuna_space, settings, VARIANT, "1")(FixedTrial(params)) == params
