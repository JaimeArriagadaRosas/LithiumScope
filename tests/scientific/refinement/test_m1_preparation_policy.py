from dataclasses import asdict
import json

import pandas as pd
import pytest

from lithiumscope.model_1.preparation.policy import CANDIDATE_POLICY, resolve_preparation_policy
from lithiumscope.model_1.preparation.prediction_data import prepare_prediction_data
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema, select_feature_schema


def test_explicit_policy_is_research_only():
    policy = resolve_preparation_policy(CANDIDATE_POLICY, 2)
    assert policy.csv_policy == "whole_file_v1"
    assert policy.rock_policy == "reported_lithology_v1"
    assert policy.research_only
    assert policy.grouping_policy == "historical_spatial"
    assert policy.qc_policy == "historical_anhydrous_bounds"
    assert resolve_preparation_policy(None, 1) is None


@pytest.mark.parametrize("name,version", [("invalid", 2), (CANDIDATE_POLICY, 1)])
def test_invalid_policy_is_rejected(name, version):
    with pytest.raises(ValueError, match="M1 preparation policy"):
        resolve_preparation_policy(name, version)


def test_policy_schema_roundtrip_and_inference():
    raw = pd.DataFrame({"Rock_type": ["MONZODIORITE", "PYROXENITE", None],
                        "SiO2": [60., 61., 62.]})
    schema = select_feature_schema(raw, include_age=False, preparation_policy=CANDIDATE_POLICY)
    schema = FeatureSchema(**json.loads(json.dumps(asdict(schema))))
    new = prepare_prediction_data(raw, "common", schema)
    old = prepare_prediction_data(raw, "common", FeatureSchema(["SiO2"], ["Rock_type"], 2))
    assert new.Rock_type.tolist() == ["plutonic", "ultramafic", "unknown"]
    assert old.Rock_type.tolist() == ["other", "pyroclastic", "unknown"]
    assert new.SiO2.tolist() == old.SiO2.tolist()


def test_research_policy_cannot_build_estimator_preprocessor():
    from lithiumscope.model_1.training.preprocessing.tabular import build_preprocessor

    schema = FeatureSchema(["SiO2"], ["Rock_type"], 2, preparation_policy=CANDIDATE_POLICY)
    with pytest.raises(ValueError, match="Research-only preparation policy"):
        build_preprocessor(schema, "random_forest")
