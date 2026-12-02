import pandas as pd

from lithiumscope.model_1.diagnostics.mamani_reconciliation import reconcile


def test_reconciliation_preserves_conflicts_and_equivalent_candidates():
    common = {"Sample": "A", "Longitude (X)": "-70", "Latitude (Y)": "-20",
              "Li_icpms": "21.9", "SiO2": "60"}
    raw = pd.DataFrame([common, {**common, "SiO2": "61"}, common])
    historical = pd.DataFrame([{**common, "Li_icpms": "21.90000000000001"}], index=[15])
    links, decisions = reconcile(raw, historical)
    assert links[0]["equivalent_raw_rows"] == [0, 2]
    assert links[0]["state"] == "identical_candidates"
    assert decisions[1]["state"] == "unrepresented_review_required"
    assert decisions[1]["differing_fields"] == ["SiO2"]
    assert decisions[1]["target_reported"]


def test_missing_and_zero_are_not_equivalent():
    raw = pd.DataFrame([{"Sample": "A", "Longitude (X)": "-70", "Latitude (Y)": "-20",
                         "Li_icpms": "", "SiO2": "60"}])
    historical = raw.assign(Li_icpms="0")
    links, decisions = reconcile(raw, historical)
    assert links[0]["state"] == "unmatched"
    assert decisions[0]["state"] == "unrepresented_review_required"
