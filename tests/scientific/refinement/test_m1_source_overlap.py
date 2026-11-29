import pandas as pd

from lithiumscope.model_1.diagnostics.source_overlap import (
    reconcile_georoc_fields, cross_source_pairs, merged_group_count,
)


def test_georoc_reconciliation_retains_conflicting_candidate():
    row = {"source_sample": "s A", "Longitude": "-70", "Latitude": "-20", "Li_icpms": "10"}
    source = pd.DataFrame([row, {**row, "Li_icpms": "20"}])
    links, omitted = reconcile_georoc_fields(source, pd.DataFrame([row], index=[42]))
    assert links[0]["equivalent_positions"] == [0]
    assert omitted[0]["harmonized_row"] == 1
    assert omitted[0]["target_reported"] is True


def test_name_match_is_review_only_and_grouping_transitive():
    common = {"Longitude": -70., "Latitude": -20., "Li_icpms": 10.,
              "Geochemistry Reference": "study", "source_publication": "[1]"}
    frame = pd.DataFrame([
        {**common, "source_dataset": "Mamani09 bootstrap", "Sample": "A"},
        {**common, "source_dataset": "GEOROC", "source_sample": "s a"},
        {**common, "source_dataset": "GEOROC", "source_sample": "s A", "Latitude": -21.},
        {**common, "source_dataset": "GEOROC", "source_sample": "s B"},
    ])
    groups = {0: "g1", 1: "g2", 2: "g3", 3: "g4"}
    pairs = cross_source_pairs(frame, groups)
    assert len(pairs) == 2
    assert all(not p["identity_certified"] for p in pairs)
    assert sum(p["same_rounded_coordinates"] for p in pairs) == 1
    assert merged_group_count(groups, pairs) == 2
    assert groups == {0: "g1", 1: "g2", 2: "g3", 3: "g4"}
