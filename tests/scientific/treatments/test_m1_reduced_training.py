import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.preparation.target_filtering import trim_target_domain, remove_confirmed_duplicates
from lithiumscope.model_1.training.preprocessing.row_selection import TrainingSelection, representative_positions
from lithiumscope.model_1.training.preprocessing.treatment_policy import search_space


def test_trim_bounds_and_identity():
    frame = pd.DataFrame({"Li": np.arange(101, dtype=float)}, index=np.arange(100, 201))
    retained, removed, bounds = trim_target_domain(frame, "Li", .025, .975)
    assert bounds == (2.5, 97.5)
    assert retained.index.tolist() == list(range(103, 198))
    assert {r["row_index"] for r in removed} == {"100","101","102","198","199","200"}
    assert len(frame) == 101


def test_only_known_exact_duplicates_removed():
    frame = pd.DataFrame({"source_dataset": ["a","a","b","unknown","unknown"],
                          "source_sample": ["s","s","s","s","s"], "Li": [10]*5})
    retained, removed = remove_confirmed_duplicates(frame)
    assert retained.index.tolist() == [0,2,3,4]
    assert removed[0]["row_index"] == "1"


def test_selection_train_only_reproducible():
    ids = pd.Index(range(100))
    x = pd.DataFrame({"Rock_type": ["granite"]*100, "SiO2": np.arange(100)}, index=ids)
    y = pd.Series(np.tile([7.,15.,25.,45.],25), index=ids)
    groups = pd.Series(np.repeat(["g1","g2"],50), index=ids)
    sources = pd.Series(["source"]*100, index=ids)
    policy = TrainingSelection(groups, sources, 100, 75, 42)
    fit_x, fit_y, fit_groups = policy.select(x.iloc[:80],y.iloc[:80])
    assert len(fit_x) == 60
    assert fit_x.index.equals(fit_y.index) and fit_x.index.equals(fit_groups.index)
    assert set(fit_x.index).isdisjoint(ids[80:])
    pd.testing.assert_frame_equal(fit_x,policy.select(x.iloc[:80],y.iloc[:80])[0])
    assert set(fit_y) == set(y.iloc[:80])


def test_small_fold_preserves_strata():
    x = pd.DataFrame({"Rock_type": list("abcd")})
    y = pd.Series([1.,2.,3.,4.])
    groups, sources = pd.Series(["g"]*4), pd.Series(["s"]*4)
    with pytest.raises(ValueError, match="strata"):
        representative_positions(x,y,groups,sources,2,42)
    assert len(TrainingSelection(groups,sources,4,2,42).select(x,y)[0]) == 4


def test_profile_no_oversampling():
    from optuna.trial import FixedTrial
    for family in ("random_forest","xgboost","svm","tabnet","hist_gradient_boosting","catboost"):
        space=search_space(family, lambda trial: {}, "reduced_nonnegative_v1")
        assert space(FixedTrial({"treatment_policy":"nonnegative"})) == {"treatment_policy":"nonnegative"}


def test_screen_reuses_fixed_test_and_selects_once(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from sklearn.model_selection import KFold
    from lithiumscope.model_1.training.execution import reduced_protocol as rp
    ids = pd.Index(range(100))
    x = pd.DataFrame({"Rock_type": ["granite"]*100, "SiO2": np.arange(100)}, index=ids)
    y = pd.Series(np.tile([7.,15.,25.,45.],25), index=ids)
    groups = pd.Series(np.repeat(["g1","g2"],50), index=ids)
    prepared = SimpleNamespace(x=x, y=y, groups=groups, frame=x.assign(source_dataset="a"),
        outer_splits=list(KFold(5,shuffle=True,random_state=42).split(x)),
        validation_strategy="kfold_random",target_domain=(5.,50.),
        audit=SimpleNamespace(dataset_sha256="a"*64))
    config={"validation":{"random_seed":42,"outer_folds":5,"prefer_spatial_groups":True},
            "optimization":{"enabled":True}, "competition":{"development_gate":{}},
            "reduced_training":{"cohort_targets":[None,80,60],"reference_rows":60}}
    summary={"training_signature":"signature"}
    tracker=SimpleNamespace(payload={"summary":summary},attach_summary=lambda **kw: summary.update(kw))
    context=SimpleNamespace(manifests=tmp_path,tables=tmp_path,tracker=tracker)
    calls=[]
    def fake_fit(data, train, test, family, params, device, policy, seed):
        selected=policy.select(data.x.iloc[train],data.y.iloc[train])[0]
        assert selected.index.intersection(data.x.iloc[test].index).empty
        calls.append((policy.cohort_target,family,tuple(test)))
        return data.y.iloc[test].to_numpy()+{None:3,80:1,60:2}[policy.cohort_target],len(selected)
    monkeypatch.setattr(rp,"_fit",fake_fit)
    effective=rp.screen_treatments(prepared,config,None,context)
    assert len(calls)==30 and effective["reduced_training"]["selected_target"]==80
    assert config["validation"]["prefer_spatial_groups"] is True
    assert effective["validation"]["prefer_spatial_groups"] is False
    assert len({(family,test) for _,family,test in calls})==10
    assert all(sum((f,t)==(family,test) for _,f,t in calls)==3 for family,test in {(f,t) for _,f,t in calls})
    assert rp.screen_treatments(prepared,config,None,context)==effective
    assert len(calls)==30
    monkeypatch.setattr(rp,"spatial_comparison",lambda *args: {"independent_holdout":False})
    fit_x,fit_y,fit_groups,report=rp.final_training_inputs(prepared,effective,None,context,None,42,True)
    assert len(fit_x)==80 and fit_x.index.equals(fit_y.index) and fit_y.index.equals(fit_groups.index)
    ledger=pd.read_csv(tmp_path/"final_training_selection.csv")
    assert ledger.retained.sum()==80 and report["training_rows"]==80 and report["evaluation_rows"]==100
