"""No-fit checks for identical evaluation rows and group-constrained additions."""
import pandas as pd
import pytest

from lithiumscope.experiments.model_1.studies.refinement.paired_plan import (
    paired_partitions, PARAMETERS, ARMS,
)


def test_extra_rows_are_never_fit_against_their_group():
    common = pd.Index([10, 20, 30, 40, 50, 60])
    groups = pd.Series(["a", "a", "b", "b", "c", "c", "b", "c"],
                       index=[10, 20, 30, 40, 50, 60, 70, 80])
    plan = paired_partitions(common, groups, folds=3)
    for fold in plan:
        train = fold["common_train"] + fold["analytical_extra_train"]
        reserved = fold["common_test"] + fold["analytical_extra_reserved"]
        assert not set(groups.loc[train]) & set(groups.loc[reserved])
        assert len(fold["common_test"]) == 2
        assert not set(fold["common_test"]) & {70, 80}
    assert sorted(i for f in plan for i in f["common_test"]) == list(common)
    assert sorted(i for f in plan for i in f["analytical_extra_reserved"]) == [70, 80]
    assert plan == paired_partitions(common, groups, folds=3)


@pytest.mark.parametrize("values", [["a", "b", "c"], ["a", "b", None]])
def test_unrepresented_or_missing_extra_group_is_rejected(values):
    groups = pd.Series(values, index=[1, 2, 3])
    with pytest.raises(ValueError):
        paired_partitions(pd.Index([1, 2]), groups, folds=2)


def test_duplicate_row_identity_is_rejected():
    groups = pd.Series(["a", "b"], index=[1, 2])
    with pytest.raises(ValueError):
        paired_partitions(pd.Index([1, 1, 2]), groups, folds=2)


def test_fixed_budget_without_early_stopping():
    assert len(PARAMETERS) * len(ARMS) * 5 == 40
    assert PARAMETERS["hist_gradient_boosting"]["early_stopping"] is False
    assert all(p["random_state"] == 42 for p in PARAMETERS.values())
