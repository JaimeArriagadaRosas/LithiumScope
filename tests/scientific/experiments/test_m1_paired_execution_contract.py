"""No-estimator-fit tests for the isolated paired campaign."""
import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.experiments.model_1.studies.refinement import paired_contract as contract
from lithiumscope.experiments.model_1.studies.refinement import paired_execution as execution
from lithiumscope.experiments.model_1.studies.refinement import paired_metrics, paired_plan
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema, build_preprocessor


def test_plan_artifact_hash_and_identity(tmp_path):
    payload = {"training_admission_authorized": False}
    identity = canonical_json_hash(payload)
    report = {"plan_id": identity, "state": "plan_ready", "fits": 0}
    for name, obj in (("plan.json", payload), ("report.json", report)):
        (tmp_path / name).write_text(json.dumps(obj), encoding="utf-8")
    manifest = {"plan_id": identity, "artifacts": {p.name: file_sha256(p) for p in tmp_path.iterdir()}}
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    assert contract.read_plan(tmp_path, expected_id=identity) == payload
    (tmp_path / "plan.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="hash mismatch"):
        contract.read_plan(tmp_path, expected_id=identity)


@pytest.mark.parametrize("execute,token", [(True, None), (True, "wrong"), (False, contract.REVIEWED_PLAN)])
def test_execution_needs_explicit_matching_authorization(execute, token):
    with pytest.raises(ValueError):
        contract.require_authorization(execute, token)


def test_default_preflight_does_not_fit_or_write(tmp_path, monkeypatch):
    monkeypatch.setattr(contract, "read_plan", lambda _: {"planned_fits": 40})
    monkeypatch.setattr(contract, "reconstruct", lambda *_: {})
    monkeypatch.setattr(execution, "evaluate_fold", lambda *_: pytest.fail("Unexpected fit"))
    output = tmp_path / "results"
    report = execution.run(tmp_path, tmp_path, tmp_path, tmp_path, output)
    assert report["fits"] == 0 and report["state"] == "execution_preflight_passed"
    assert not output.exists()


@pytest.mark.parametrize("algorithm", list(paired_plan.PARAMETERS))
def test_same_stable_transform_components_as_ordinary_training(algorithm):
    historical = FeatureSchema(["SiO2"], ["Rock_type"], 2, "stable_v1")
    experimental = FeatureSchema(["SiO2"], ["Rock_type"], 2, "stable_v1",
                                 "m1_grouped_analytical_v1")
    ordinary = build_preprocessor(historical, algorithm)
    research = execution.make_study_pipeline(experimental, algorithm,
                                             paired_plan.PARAMETERS[algorithm]).named_steps["preprocessor"]
    assert repr(ordinary) == repr(research)
    with pytest.raises(ValueError, match="Research-only"):
        build_preprocessor(experimental, algorithm)


def test_extra_rows_excluded_from_primary_and_group_leak_rejected():
    fold = {"fold": 1, "common_train": [1, 2], "common_test": [3],
            "analytical_extra_train": [4], "analytical_extra_reserved": [5]}
    groups = pd.Series(["a", "a", "b", "a", "b"], index=[1, 2, 3, 4, 5])
    assert execution.fold_rows(fold, "D_analytical", groups) == ([1, 2, 4], [3], [5])
    assert execution.fold_rows(fold, "A_frozen", groups) == ([1, 2], [3], [])
    groups.loc[4] = "b"
    with pytest.raises(ValueError, match="isolation"):
        execution.fold_rows(fold, "D_analytical", groups)


def test_fold_predicts_only_reserved_and_fits_only_train(monkeypatch):
    class FakePipeline:
        def fit(self, x, y):
            assert x.index.tolist() == y.index.tolist() == [1, 2, 4]
        def predict(self, x):
            assert x.index.tolist() == [3, 5]
            return np.array([2., 3.])
    monkeypatch.setattr(execution, "make_study_pipeline", lambda *_: FakePipeline())
    item = SimpleNamespace(x=pd.DataFrame({"SiO2": [1., 2., 3., 4., 5.]}, index=range(1, 6)),
                           y=pd.Series([1., 2., 3., 4., 5.], index=range(1, 6)),
                           schema=FeatureSchema(["SiO2"], [], 2, "stable_v1"))
    groups = pd.Series(["a", "a", "b", "a", "b"], index=range(1, 6))
    fold = {"fold": 1, "common_train": [1, 2], "common_test": [3],
            "analytical_extra_train": [4], "analytical_extra_reserved": [5]}
    frame, timing = execution.evaluate_fold(item, groups, fold, "D_analytical", "random_forest", {})
    assert frame.evaluation.tolist() == ["common", "extra_reserved"]
    assert timing["train_rows"] == 3


def test_paired_metrics_reject_incomplete_and_separate_extra():
    plan = {"partitions": [{"fold": 1, "common_test": [1, 2], "analytical_extra_reserved": [3]}]}
    rows = []
    for algorithm in paired_plan.PARAMETERS:
        for arm in paired_plan.ARMS:
            for i in ([1, 2, 3] if arm == "D_analytical" else [1, 2]):
                rows.append(dict(algorithm=algorithm, arm=arm, fold=1, row_id=i,
                                 evaluation="common" if i != 3 else "extra_reserved", group="g",
                                 actual=float(i*100), predicted=float(i*100 if i != 3 else 0),
                                 outside_numeric_range=0, unseen_categories=0, unsupported_numeric_features=0))
    frame = pd.DataFrame(rows)
    summary, folds, groups, deltas = paired_metrics.summarize(frame, plan)
    assert len(summary) == 8 and summary.rmse.eq(0).all()
    assert summary.rows.eq(2).all() and len(deltas) == 12
    with pytest.raises(ValueError, match="Incomplete"):
        paired_metrics.summarize(frame.iloc[1:], plan)
