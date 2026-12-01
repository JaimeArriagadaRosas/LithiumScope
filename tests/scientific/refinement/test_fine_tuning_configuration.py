from copy import deepcopy

import pytest

from lithiumscope.model_1.fine_tuning.configuration.policy import APPROVED, load_policy, validate_policy
from lithiumscope.model_1.fine_tuning.contracts import POLICY, EFFECTIVE_CONFIG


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
    from lithiumscope.model_1.fine_tuning.search_space import configured_space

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
    from lithiumscope.model_1.fine_tuning.search_space import candidate_space
    center = {"n_estimators": 400, "learning_rate": .05, "max_depth": 6,
              "subsample": .9, "colsample_bytree": .9, "treatment_policy": "nonnegative"}
    settings = {"centers": {"xgboost": {"1": center}}, "linear_radius_fraction": .35, "log_factor": 3.}
    params = {**center, "min_child_weight": 1., "gamma": 0., "reg_alpha": 0., "reg_lambda": 1.}
    assert candidate_space("xgboost", optuna_space, settings, "1")(FixedTrial(params)) == params


def test_candidate_policy_is_distinct_from_frozen_campaign():
    from lithiumscope.core.config import load_config
    from lithiumscope.model_1.fine_tuning.configuration.policy import validate_candidate_policy
    config = load_config("model_1_fine_tuning")
    assert validate_candidate_policy(config["candidate"])["families"] == {"xgboost": 32, "hist_gradient_boosting": 20}
    assert load_policy() == APPROVED


def test_weighting_grid_only_changes_treatment():
    from optuna.trial import FixedTrial
    from lithiumscope.model_1.fine_tuning.search_space import weighted_candidate_space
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
    from lithiumscope.core.config import load_config
    from lithiumscope.model_1.fine_tuning.configuration.policy import validate_tail_policy
    config = load_config("model_1_fine_tuning")
    tail = validate_tail_policy(config["candidate"]["tail_refinement"])
    assert len(tail["strategies"]) == 2
    assert all(len(choices) == 3 for choices in tail["strategies"].values())
    assert load_policy() == APPROVED
