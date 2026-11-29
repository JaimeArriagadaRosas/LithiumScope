import pandas as pd

from lithiumscope.datasets.adapters.georoc.metadata import reported_rock_label, add_reported_rock
from lithiumscope.datasets.management.sources.georoc_metadata_candidate import FIELDS, reconcile, restore, bibliography


def test_reported_rock_is_conservative():
    assert reported_rock_label("/ TUFF [30009]") == "TUFF"
    assert pd.isna(reported_rock_label("/ GRANITE [1] / TUFF [2]"))
    assert pd.isna(reported_rock_label("unknown"))
    assert pd.isna(reported_rock_label("/ NOT GIVEN [1]"))
    frame = pd.DataFrame({"source_rock_class": ["/ TUFF [1]", "/ TUFF [1]"], "Rock_type": [None, "granite"]})
    assert add_reported_rock(frame).Rock_type.tolist() == ["TUFF", "granite"]


def test_metadata_candidate_keeps_ambiguous_and_unmatched_rows():
    base = {field: None for field in FIELDS}
    raw = pd.DataFrame([{**base, "UNIQUE_ID": str(i), "SAMPLE NAME": name, "LI(PPM)": "10",
                         "LONGITUDE MIN": "-70", "LONGITUDE MAX": "-70", "LATITUDE MIN": "-20",
                         "LATITUDE MAX": "-20", "ROCK CLASS": "/ TUFF [1]", "CITATIONS": "[1]",
                         "LOCATION": "reported location"} for i, name in enumerate(["A", "B", "B"], 1)])
    frozen = pd.DataFrame({"source_dataset": ["GEOROC"] * 3 + ["Mamani"],
                           "source_sample": ["A", "B", "C", "D"], "Li_icpms": ["10"] * 4,
                           "Longitude": ["-70"] * 4, "Latitude": ["-20"] * 4,
                           "Rock_type": [None, None, None, "granite"], "Location": [None] * 4,
                           "Geochemistry Reference": [None] * 4})
    linkage = reconcile(frozen, raw)
    assert linkage.match_state.tolist() == ["unique", "ambiguous", "unmatched"]
    assert linkage.candidate_ids.tolist() == ["1", "2;3", ""]
    result = restore(frozen, linkage)
    assert result.Rock_type.iloc[0] == "TUFF"
    assert result.Rock_type.iloc[1:3].isna().all()
    assert result.Rock_type.iloc[3] == "granite"
    assert result.Li_icpms.tolist() == frozen.Li_icpms.tolist()
    assert result.source_unique_id.iloc[1:3].isna().all()


def test_original_export_bibliography_resolves_footer_without_joining_it_as_sample():
    row = {"UNIQUE_ID": "123", "LI(PPM)": "10", "CITATIONS": "[1]",
           "ROCK CLASS": "/ TUFF [1]", "LOCATION": "L", "MATERIAL": "/ WR [1]"}
    primary = pd.DataFrame([row, {"CITATIONS": "[1] Study A"}])
    filtered = pd.DataFrame([{**row, "UNIQUE_ID": "123.0", "LI(PPM)": "10.0"}])
    assert bibliography(primary, filtered).to_dict("records") == [
        {"citation_id": "1", "reference": "Study A"}]
