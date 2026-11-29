import pandas as pd
import pytest

from lithiumscope.model_1.validation.identity_grouping import (
    name_links, group_reported_names, merge_constraints, publication_sensitivity,
)
from lithiumscope.model_1.preparation.policy import GROUPED_POLICY, resolve_preparation_policy
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema, build_preprocessor


def fixture():
    raw = pd.DataFrame([
        {"source_dataset": "Mamani09 bootstrap", "Sample": " A "},
        {"source_dataset": "GEOROC", "source_sample": "s a", "source_publication": "[1]"},
        {"source_dataset": "Mamani09 bootstrap", "Sample": "B"},
        {"source_dataset": "GEOROC", "source_sample": "s B", "source_publication": "[2]"},
        {"source_dataset": "GEOROC", "source_sample": "s C", "source_publication": "[1][2]"},
        {"source_dataset": "GEOROC", "source_sample": "s unknown"},
        {"source_dataset": "Mamani09 bootstrap", "Sample": "unknown"},
    ], index=[10, 11, 12, 13, 14, 15, 16])
    groups = pd.Series(["g1", "g2", "g2", "g3", "g4", "g5", "g6"],
                       index=raw.index, dtype="string")
    return raw, groups


def test_cross_source_constraints_merge_whole_groups_transitively():
    raw, groups = fixture()
    assert name_links(raw, groups) == [("a", 10, 11), ("b", 12, 13)]
    expected = ["g1", "g1", "g1", "g1", "g4", "g5", "g6"]
    assert group_reported_names(raw, groups).tolist() == expected
    assert group_reported_names(raw.assign(Li_icpms=999), groups).tolist() == expected
    assert groups.tolist() == ["g1", "g2", "g2", "g3", "g4", "g5", "g6"]


def test_group_constraints_are_order_independent_and_preserve_alignment():
    _, groups = fixture()
    links = [(10, 11), (12, 13)]
    pd.testing.assert_series_equal(merge_constraints(groups, links),
                                   merge_constraints(groups, links[::-1]))
    with pytest.raises(ValueError, match="ineligible"):
        merge_constraints(groups, [(10, 99)])


def test_publication_is_separate_sensitivity_not_identity():
    raw, groups = fixture()
    merged = group_reported_names(raw, groups)
    stressed, rows = publication_sensitivity(raw, merged)
    assert merged.nunique() == 4
    assert stressed.nunique() == 3
    assert len(rows) == 2


def test_missing_groups_fail_closed():
    raw, groups = fixture()
    with pytest.raises(ValueError, match="spatial groups"):
        group_reported_names(raw, None)
    with pytest.raises(ValueError, match="spatial groups"):
        group_reported_names(raw, groups.mask(groups.eq("g1")))


def test_grouping_policy_remains_research_only():
    policy = resolve_preparation_policy(GROUPED_POLICY, 2)
    assert policy.grouping_policy == "spatial_cross_source_name_v1"
    assert policy.research_only
    with pytest.raises(ValueError, match="Research-only"):
        build_preprocessor(FeatureSchema(["MgO"], [], 2, preparation_policy=GROUPED_POLICY), "random_forest")
