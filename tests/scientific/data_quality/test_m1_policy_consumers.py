"""No-fit regression checks for the research preparation boundary."""
from dataclasses import dataclass
import json
from types import SimpleNamespace

import pandas as pd
import pytest

from lithiumscope.model_1.preparation.policy import GROUPED_POLICY
from lithiumscope.model_1.preparation.research_guard import (
    RESEARCH_DIGESTS, require_training_admission, require_training_source,
)
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema, build_preprocessor
from lithiumscope.model_1.training.preprocessing.variants import feature_variant, ABLATIONS


@dataclass
class Prepared:
    schema: FeatureSchema
    x: pd.DataFrame


@pytest.mark.parametrize("variant", list(ABLATIONS))
def test_ablation_preserves_research_policy(variant):
    schema = FeatureSchema(["SiO2", "Longitude"], ["Rock_type"], 2, "stable_v1", GROUPED_POLICY)
    prepared = Prepared(schema, pd.DataFrame({"SiO2": [60.], "Longitude": [-70.], "Rock_type": ["volcanic"]}))
    changed = feature_variant(prepared, variant)
    assert changed.schema.preparation_policy == GROUPED_POLICY
    with pytest.raises(ValueError, match="Research-only preparation policy"):
        build_preprocessor(changed.schema, "random_forest")


def test_old_schema_without_policy_is_supported():
    schema = SimpleNamespace(numeric=["SiO2"], categorical=["Rock_type"],
                             preparation_version=2, preprocessing_policy="stable_v1")
    require_training_admission(schema=schema)
    assert build_preprocessor(schema, "random_forest") is not None


@pytest.mark.parametrize("digest", sorted(RESEARCH_DIGESTS))
def test_known_source_hash_is_blocked_even_with_legacy_schema(digest):
    with pytest.raises(ValueError, match="Research-only dataset"):
        require_training_admission(schema=FeatureSchema(["SiO2"], []), source_sha256=digest)


def test_new_research_snapshot_cannot_enter_ordinary_training(tmp_path):
    path = tmp_path / "dataset.csv"
    path.write_text("SiO2\n60\n", encoding="utf-8")
    require_training_source(path)
    (tmp_path / "manifest.json").write_text(json.dumps({
        "identity": {"policy": {"training_admission_authorized": False}}}), encoding="utf-8")
    with pytest.raises(ValueError, match="Research-only dataset"):
        require_training_source(path)


def test_preflight_rejects_research_before_accessing_config():
    from lithiumscope.model_1.validation.training_preflight import run_model_1_preflight

    prepared = SimpleNamespace(schema=FeatureSchema(["SiO2"], [], 2, preparation_policy=GROUPED_POLICY))
    with pytest.raises(ValueError, match="Research-only preparation policy"):
        run_model_1_preflight(prepared, {}, None)
