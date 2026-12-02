import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.academic.protocol import (
    academic_contract, align_academic, random_splits,
)


def test_academic_contract_is_not_spatial_or_direct_comparison():
    contract = academic_contract()
    assert contract["rows"] == 3263
    assert contract["benchmark"]["rows"] == 681
    assert contract["benchmark"]["rmse_mean"] == 5.361
    assert contract["benchmark"]["r2_mean"] == .499
    assert contract["max_inner_fits"] == 1200
    assert contract["max_outer_fits"] == 15
    assert not contract["spatial_centers_reused"]
    assert not contract["direct_comparability"]
    assert not contract["release_eligible"]
    assert not contract["execution_authorized"]


def test_random_folds_are_row_disjoint_but_not_group_disjoint():
    x = pd.DataFrame({"x": np.arange(20.)})
    y = pd.Series(np.arange(20.))
    groups = pd.Series(["same"] * 20)
    splits = random_splits(x, y)
    assert len(splits) == 5
    assert all(not set(tr) & set(te) for tr, te in splits)
    assert all(set(groups.iloc[tr]) & set(groups.iloc[te]) for tr, te in splits)
    np.testing.assert_array_equal(np.sort(np.concatenate([te for _, te in splits])), np.arange(20))
    assert all(np.array_equal(te, other[1]) for (_, te), other in zip(splits, random_splits(x, y)))


def test_academic_oof_alignment_rejects_spatial_or_altered_fold_ids():
    x = pd.DataFrame({"x": np.arange(20.)})
    y = pd.Series(np.arange(20.))
    groups = pd.Series(["same"] * 20)
    splits = random_splits(x, y)
    fold = np.zeros(len(x), int)
    for i, (_, te) in enumerate(splits, 1):
        fold[te] = i
    table = pd.DataFrame({"row_id": x.index.astype(str), "fold": fold,
                          "group": groups, "truth": y, "prediction": y + 1.})
    assert align_academic(table.iloc[::-1], x, y, groups, splits).row_id.tolist() == list(x.index.astype(str))
    bad = table.copy()
    bad.loc[0, "fold"] = 99
    with pytest.raises(ValueError, match="partition"):
        align_academic(bad, x, y, groups, splits)
    with pytest.raises(ValueError, match="population"):
        align_academic(table.iloc[:-1], x, y, groups, splits)


def academic_fixture():
    from lithiumscope.model_1.fine_tuning.academic.protocol import AcademicData
    from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema

    x = pd.DataFrame({"x": np.arange(30.)})
    y = x.x + 1.
    groups = pd.Series(np.repeat(["a", "b", "c"], 10))
    splits = random_splits(x, y)
    fold_ids = np.zeros(len(x), dtype=int)
    for i, (_, te) in enumerate(splits, 1):
        fold_ids[te] = i
    table = pd.DataFrame({"row_id": x.index.astype(str), "fold": fold_ids,
                          "group": groups, "truth": y, "prediction": y + 2.})
    controls = {name: table.copy() for name in ("academic_pilot", "hgb_canonical", "ridge_high_support")}
    return AcademicData(x, y, groups, FeatureSchema(["x"], []), splits, controls, {})


def fake_report(family, fold):
    return {"family": family, "outer_fold": fold, "scope": "academic_outer_train_only",
            "spatial_centers_reused": False, "promotion": False, "attempted": 16,
            "terminal": 16, "complete_valid": 16, "completed": 16, "pruned": 0,
            "failed": 0, "evaluated_inner_folds": 80, "best_value": 1.,
            "best_trial": 0, "best_params": {"treatment_policy": "nonnegative"},
            "contract": {"identity": str(fold)}}


def test_academic_outer_reuses_sealed_folds(tmp_path, monkeypatch):
    from lithiumscope.model_1.fine_tuning.academic import evaluation
    from lithiumscope.resources.detection.device import DeviceInfo

    data = academic_fixture()
    calls = []

    def optimize(family, x, y, groups, schema, device, *, fold, storage_path, completed_only=False):
        assert set(x.index) == set(data.x.index[data.splits[fold - 1][0]])
        storage_path.touch()
        return fake_report(family, fold)

    def fit(data, family, device, tr, te, params):
        assert not set(tr) & set(te)
        calls.append(1)
        return data.x.iloc[te].x.to_numpy() + 1.

    monkeypatch.setattr(evaluation, "optimize_academic_train", optimize)
    monkeypatch.setattr(evaluation, "_fit_outer", fit)
    monkeypatch.setattr(evaluation, "evaluation_identity", lambda *a, **k: "test-identity")
    device = DeviceInfo("cpu", "CPU", 1, False, False, False)
    root = tmp_path / "checkpoints"
    result, metrics, _ = evaluation.evaluate_academic_family(data, "random_forest", device, root)
    assert len(calls) == 5 and len(result) == 30
    assert not metrics.resumed.any()
    cached, metrics, _ = evaluation.evaluate_academic_family(data, "random_forest", device, root)
    assert len(calls) == 5 and metrics.resumed.all()
    pd.testing.assert_frame_equal(result, cached)
    (root / "random_forest__academic_v1/fold_01/fold_01.json").write_text("{}")
    with pytest.raises(ValueError, match="Unresolved"):
        evaluation.evaluate_academic_family(data, "random_forest", device, root)
    assert len(calls) == 5


def test_academic_comparison_preserves_controls_and_no_release(tmp_path):
    from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
    from lithiumscope.model_1.fine_tuning.academic.evidence import compare_academic, publish_academic, OUTPUTS
    from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES

    data = academic_fixture()
    results = {}
    for family in FAMILIES:
        table = data.controls["academic_pilot"].copy()
        table["prediction"] = table.truth + 1.
        metrics = pd.DataFrame([{"fold": fold, **regression_metrics(part.truth, part.prediction).to_dict()}
                                for fold, part in table.groupby("fold")])
        results[family] = table, metrics, [fake_report(family, fold) for fold in range(1, 6)]
    sheets, reports = compare_academic(data, results)
    assert len(sheets["summary"]) == 6
    assert len(sheets["predictions"]) == 180
    assert len(sheets["paired_controls"]) == 45
    assert (sheets["paired_controls"].delta_sse < 0).all()
    assert not sheets["summary"].release_eligible.any()
    assert not sheets["summary"].direct_comparability.any()
    contract = {"academic": {"policy": {"rows": len(data.y)}}}
    manifest = publish_academic(tmp_path, sheets, reports, contract)
    import json
    assert set(json.loads(manifest.read_text())["outputs"]) == OUTPUTS
    with pytest.raises(ValueError, match="Incomplete"):
        compare_academic(data, {})
    with pytest.raises(ValueError, match="Incomplete or duplicate"):
        publish_academic(tmp_path / "broken", {**sheets, "predictions": sheets["predictions"].iloc[:-1]}, reports, contract)
    assert not (tmp_path / "broken/manifest.json").exists()


def test_academic_execution_remains_gated():
    from lithiumscope.model_1.fine_tuning.academic.pipeline import run_academic, execute_verified_academic

    with pytest.raises(RuntimeError, match="not authorized"):
        run_academic(None)
    with pytest.raises(RuntimeError, match="not authorized"):
        execute_verified_academic(None, None)


def test_consolidation_rechecks_relocated_source_inputs(tmp_path):
    from lithiumscope.core.reproducibility.hashing import file_sha256
    from lithiumscope.model_1.fine_tuning.outcomes.finalization import _verify_source_inputs
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader

    logical = "results/generalization/model_1_oasis_like/pilot/predictions.csv"
    physical = tmp_path / "results/model_1/experiments/benchmarks/oasis/pilot/predictions.csv"
    physical.parent.mkdir(parents=True)
    physical.write_text("row_id,prediction\n1,2\n", encoding="utf-8")
    source = tmp_path / "data/source.csv"
    source.parent.mkdir()
    source.write_text("Li_icpms\n2\n", encoding="utf-8")
    digest = file_sha256(physical)
    source_sha = file_sha256(source)
    academic = {"state": "complete", "fits": 0, "promotion": False,
                "inputs": {logical: digest, "data/source.csv": source_sha}}
    spatial = {**academic, "partition_changed": False, "source_sha256": source_sha,
               "inputs": dict(academic["inputs"])}
    reader = Reader(tmp_path)
    _verify_source_inputs(reader, spatial, academic)
    assert reader.hashes == spatial["inputs"]
    assert not (tmp_path / logical).exists()
    physical.write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="Evidence hash differs"):
        _verify_source_inputs(Reader(tmp_path), spatial, academic)


def test_consolidation_rejects_academic_inputs_not_bound_to_spatial_preflight(tmp_path):
    from lithiumscope.model_1.fine_tuning.outcomes.finalization import _verify_source_inputs
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader

    source = {"state": "complete", "fits": 0, "promotion": False}
    academic = {**source, "inputs": {"data/source.csv": "a" * 64}}
    spatial = {**source, "partition_changed": False, "source_sha256": "b" * 64,
               "inputs": {"data/source.csv": "b" * 64}}
    with pytest.raises(ValueError, match="Academic source inputs differ"):
        _verify_source_inputs(Reader(tmp_path), spatial, academic)
