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
