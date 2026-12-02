"""Comparison safety, matched-sample correctness and spatial uncertainty."""
import numpy as np
import pandas as pd
import pytest

from lithiumscope.experiments.integrated.compare_vnext_trained_runs import (
    check_m2_identical_protocol,
    classification_metrics,
    group_bootstrap_gain,
    pair_shared_m1,
    regression_metrics,
)


def test_m1_common_samples_only_and_ambiguity_excluded():
    old = pd.DataFrame({
        "source_dataset": ["GEOROC"]*4,
        "Longitude": [-70.,-71.,-71.,-72.],
        "Latitude": [-23.,-24.,-24.,-25.],
        "y_true": [3.,4.,4.,5.],
        "spatial_group": ["A","B","B","C"],
        "outer_fold": [1,2,2,3],
        "prediction": [2.,3.,5.,4.],
    })
    new = old.copy()
    new["prediction"] = [3.,3.9,4.1,5.]
    new["outer_fold"] = [2,3,3,1]
    new = pd.concat([new, pd.DataFrame([{
        "source_dataset": "GEOROC", "Longitude": -73.,
        "Latitude": -26., "y_true": 6., "spatial_group": "D",
        "outer_fold": 4, "prediction": 5.5,
    }])], ignore_index=True)
    paired, meta = pair_shared_m1(old,new)
    assert len(paired)==2
    assert meta["excluded_old"]==2
    assert meta["different_outer_fold"]==2
    assert set(paired.y_true)=={3,5}


def test_m1_safety_rejects_wrong_group():
    old = pd.DataFrame([{
        "source_dataset":"GEOROC", "Longitude":-70.,
        "Latitude":-23., "y_true":5., "spatial_group":"A",
        "outer_fold":1, "prediction":4.,
    }])
    new = old.copy()
    new["spatial_group"]="B"
    with pytest.raises(ValueError,match="spatial group"):
        pair_shared_m1(old,new)


def test_paired_m1_rmse_mae_metrics():
    y = np.array([10.,15.,20.])
    o = np.array([8.,10.,22.])
    n = np.array([9.,14.,21.])
    old=regression_metrics(y,o)
    new=regression_metrics(y,n)
    assert old["rmse"]>new["rmse"]
    assert old["mae"]>new["mae"]


def test_group_bootstrap_is_deterministic_and_grouped():
    y=np.array([1.,2.,3.,4.,5.,6.])
    old=np.array([2.,3.,4.,5.,6.,7.])
    new=y.copy()
    group=np.array(["a","a","b","b","c","c"])
    a=group_bootstrap_gain(y,old,new,group,metric="rmse",repeats=100)
    b=group_bootstrap_gain(y,old,new,group,metric="rmse",repeats=100)
    assert a==b
    assert a["spatial_groups"]==3
    assert a["ci95_group_lower"]>0


def test_classification_improves_calibration_without_discrimination_gain():
    y=np.array([0,0,1,1])
    score=np.array([.05,.10,.15,.20])
    transformed=np.array([.35,.40,.60,.65])
    old=classification_metrics(y,score)
    new=classification_metrics(y,transformed)
    assert new["roc_auc"]==old["roc_auc"]
    assert new["average_precision"]==old["average_precision"]
    assert new["brier"]<old["brier"]


def test_m2_checks_frozen_manifest_and_fold_identity(tmp_path):
    old=tmp_path/"old"
    new=tmp_path/"new"
    for directory, sha in ((old,"abc"),(new,"different")):
        (directory/"manifests").mkdir(parents=True)
        (directory/"run.json").write_text(
            '{"state":"completed","summary":{"dataset_sha256":"'+sha+'"}}'
        )
        (directory/"manifests/scientific_folds.json").write_text("[]")
    x=pd.DataFrame({
        "y_true":[0,1], "li_ppm":[2.,3.], "outer_fold":[1,2]
    })
    meta=pd.DataFrame({"spatial_group":["A","B"]})
    with pytest.raises(ValueError,match="fingerprints"):
        check_m2_identical_protocol(old,new,x,x,meta)


def test_bootstrap_refuses_unpaired_inputs():
    with pytest.raises(ValueError,match="differ"):
        group_bootstrap_gain(
            [0,1,0], [.1,.2], [.2,.3,.4],
            ["a","b","c"], metric="brier"
        )


def test_comparison_modules_are_canonical():
    from lithiumscope.experiments.integrated import compare_vnext_trained_runs as runner
    from lithiumscope.experiments.integrated.comparison.compare_m1 import compare_m1
    from lithiumscope.experiments.integrated.comparison.compare_m2 import compare_m2
    assert runner.compare_m1 is compare_m1
    assert runner.compare_m2 is compare_m2


def test_comparison_default_output_follows_explicit_root(tmp_path, monkeypatch):
    from contextlib import nullcontext
    from lithiumscope.experiments.integrated import compare_vnext_trained_runs as runner
    monkeypatch.setattr(runner, "run_log", lambda *args: nullcontext())
    monkeypatch.setattr(runner, "compare_m1", lambda root, output: {"root": str(root)})
    monkeypatch.setattr(runner, "compare_m2", lambda root, output: {"root": str(root)})
    report = runner.run(tmp_path)
    assert report["model_1"]["root"] == str(tmp_path.resolve())
    assert (tmp_path / "results/experiments/integrated/vnext_20261106/stage5_training_comparison/comparison_summary.json").is_file()
