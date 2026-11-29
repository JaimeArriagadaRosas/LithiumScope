import pandas as pd
import pytest

from lithiumscope.datasets.validation.chemistry.primary_overlay import overlay_reviewed_assays, BALANCE_COLUMN
from lithiumscope.model_1.preparation.policy import ANALYTICAL_POLICY, resolve_preparation_policy
from lithiumscope.model_1.preparation.detection_limits import clean_detection_limits
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema, build_preprocessor


def fixture(censored=False):
    raw = pd.DataFrame([{"source_dataset": "GEOROC", "source_publication": "[30009]",
                         "source_unique_id": "1", "source_sample": "s A", "Li_icpms": "10",
                         "Latitude": "-20", "Longitude": "-70", "SUM (no water)": "90",
                         "MgO": "0" if censored else "1"}])
    record = {"frozen_row": 0, "sample": "A", "source_unique_id": "1", "Li_ppm": 10.,
              "latitude": -20., "longitude": -70., "identity_verified": True,
              "basis_reviewed": True, "issues": [], "historical_sum": 90.,
              "reported_total": 99., "reported_loi": 9.,
              "state": "reported_balance_with_unquantified_components" if censored else "reconciled_reported_balance",
              "primary_censored_components": ["MgO"] if censored else [],
              "historical_zero_for_censored": ["MgO"] if censored else [],
              "primary_major_raw": {"MgO": "b.d.l." if censored else "1"}}
    return raw, record


def test_quantified_primary_total_separate_from_historical_balance():
    raw, record = fixture()
    result, decisions = overlay_reviewed_assays(raw, [record], "a" * 64)
    assert float(result.at[0, BALANCE_COLUMN]) == 99
    assert result.at[0, "SUM (no water)"] == "90"
    assert result.at[0, "MgO"] == "1"
    assert not decisions[0]["training_admission_authorized"]


def test_censored_marker_restored_without_qc_override():
    raw, record = fixture(True)
    result, _ = overlay_reviewed_assays(raw, [record], "a" * 64)
    assert result.at[0, BALANCE_COLUMN] == "90"
    assert result.at[0, "MgO"] == "bdl"
    assert result.at[0, "source_qc_primary_mgo_raw"] == "b.d.l."
    evidence = []
    cleaned = clean_detection_limits(result, version=2, evidence=evidence)
    assert pd.isna(cleaned.at[0, "MgO"])
    assert evidence[0]["censor_type"] == "unquantified"


@pytest.mark.parametrize("field,value", [("source_unique_id", "2"), ("identity_verified", False),
                                         ("issues", ["mismatch"]), ("Li_ppm", 20.)])
def test_invalid_evidence_rejected(field, value):
    raw, record = fixture()
    record[field] = value
    with pytest.raises(ValueError):
        overlay_reviewed_assays(raw, [record], "a" * 64)


def test_analytical_policy_is_research_only():
    policy = resolve_preparation_policy(ANALYTICAL_POLICY, 2)
    assert policy.research_only
    schema = FeatureSchema(["MgO"], [], 2, preparation_policy=ANALYTICAL_POLICY)
    with pytest.raises(ValueError, match="Research-only"):
        build_preprocessor(schema, "random_forest")
