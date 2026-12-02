"""Research preparation identity must survive persistence and not enter old workflows."""
import json
from types import SimpleNamespace

import joblib
import pandas as pd
import pytest

from lithiumscope.model_1.preparation.policy import GROUPED_POLICY
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema
from lithiumscope.model_1.prediction import predictor
from lithiumscope.persistence.model_deserialization import load_model_artifact
from lithiumscope.persistence.save_model import _serializable_schema
from lithiumscope.experiments.generalization import prepared


def research_source(tmp_path):
    path = tmp_path / "dataset.csv"
    path.write_text("SiO2\n60\n", encoding="utf-8")
    (tmp_path / "manifest.json").write_text(json.dumps({
        "identity": {"policy": {"training_admission_authorized": False}}}), encoding="utf-8")
    return path


def test_ordinary_prepare_version_rejects_research_before_config(tmp_path):
    with pytest.raises(ValueError, match="Research-only dataset"):
        prepared.prepare_version("model_1", research_source(tmp_path), run_eda=False)


def test_ordinary_save_snapshot_rejects_research_before_writing(tmp_path):
    source = research_source(tmp_path)
    root = tmp_path / "prepared"
    with pytest.raises(ValueError, match="Research-only dataset"):
        prepared.save_snapshot(root, "key", "model_1", source, *([None] * 7))
    assert not root.exists()


def test_ordinary_eda_cache_rejects_research(tmp_path):
    from lithiumscope.experiments.data_lab.workflow import key_for
    with pytest.raises(ValueError, match="Research-only dataset"):
        key_for("model_1", research_source(tmp_path))


def test_schema_survives_real_joblib_and_json_roundtrip(tmp_path):
    schema = FeatureSchema(["SiO2"], ["Rock_type"], 2, "stable_v1", GROUPED_POLICY)
    path = tmp_path / "schema.joblib"
    joblib.dump({"schema": schema}, path)
    restored = load_model_artifact(path, model_group="model_1")["schema"]
    assert restored == schema
    assert FeatureSchema(**json.loads(json.dumps(_serializable_schema(restored)))) == schema


@pytest.mark.parametrize("suffix,policy,expected", [
    (".csv", GROUPED_POLICY, {"csv_policy": "whole_file_v1"}),
    (".csv", None, {}),
    (".xlsx", GROUPED_POLICY, {}),
])
def test_prediction_file_reader_policy(tmp_path, monkeypatch, suffix, policy, expected):
    calls = []
    def read(path, **kwargs):
        calls.append(kwargs)
        return pd.DataFrame({"SiO2": [60.]})
    monkeypatch.setattr(predictor, "load_data", read)
    schema = SimpleNamespace(preparation_version=2, preparation_policy=policy)
    predictor.load_prediction_input(tmp_path / ("sample" + suffix), schema)
    assert calls == [expected]
