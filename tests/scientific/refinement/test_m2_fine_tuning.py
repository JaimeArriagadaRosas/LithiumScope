"""Small regression checks for bounded M2 refinement; no production data or acquisition."""
from contextlib import nullcontext
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import GroupKFold
from sklearn.tree import DecisionTreeClassifier

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.model_2.fine_tuning.policy import validate_policy,effective_optimization,search_space
from lithiumscope.model_2.fine_tuning.objective import fold_utilities
from lithiumscope.model_2.fine_tuning.calibration import select_mode,choose_calibration
from lithiumscope.model_2.fine_tuning.reference import partition_identity,check_oof_identity
from lithiumscope.model_2.fine_tuning.optimization import optimize_refinement
from lithiumscope.model_2.fine_tuning.comparison import decision


def policy():
    return validate_policy(load_config("model_2_fine_tuning"))


def test_policy_does_not_mutate_canonical_training():
    cfg=load_config("model_2")
    p=policy()
    opt=effective_optimization(cfg["optimization"],p)
    assert set(opt["per_algorithm_trials"])=={"random_forest","extra_trees"}
    assert 2*5*3*p["trials"]+3*p["trials"]==396
    assert not opt["pruning"]["enabled"] and cfg["optimization"]["pruning"]["enabled"]
    assert cfg["optimization"]["per_algorithm_trials"]["random_forest"]==16


def test_gap_and_instability_penalties_do_not_reward_underfitting():
    p=policy()
    stable=[dict(auc=.7,ap=.45,prevalence=.25,gap=.1)]*3
    unstable=[dict(r,auc=a) for r,a in zip(stable,[.5,.7,.9])]
    overfit=[dict(r,gap=.35) for r in stable]
    weak=[dict(r,auc=.5,ap=.25,gap=0.) for r in stable]
    expected=.7+.1*(.45-.25)-.15*.1
    assert np.mean(fold_utilities(stable,p))==pytest.approx(expected)
    assert all(np.mean(fold_utilities(rows,p))<expected for rows in (unstable,overfit,weak))


def test_calibration_selection_requires_discrimination_and_operating_quality():
    p=policy()
    raw=dict(brier_score=.20,roc_auc=.66,average_precision=.40,balanced_accuracy=.60)
    improved=dict(raw,brier_score=.18)
    assert select_mode(raw,improved,p)=="spatial_sigmoid"
    for key in ("roc_auc","average_precision","balanced_accuracy"):
        assert select_mode(raw,dict(improved,**{key:.5 if key!="average_precision" else .3}),p)=="legacy"
    assert select_mode(raw,dict(raw,brier_score=.199),p)=="legacy"


def test_calibration_uses_identical_reserved_development_rows(monkeypatch):
    from lithiumscope.model_2.fine_tuning import calibration
    n=36
    y=pd.Series(np.tile([0,1],n//2))
    x=pd.DataFrame({"signal":np.where(y,.9,.1)})
    g=pd.Series(np.repeat(np.arange(6),6))
    calls=[]
    class Estimator:
        def __init__(self,mode,train):
            self.mode=mode
            self.train=set(train)
        def predict_proba(self,data):
            assert not self.train&set(data.index)
            s=data.signal.to_numpy() if self.mode=="spatial_sigmoid" else np.where(data.signal>.5,.6,.4)
            return np.column_stack([1-s,s])
    def fit(algorithm,device,seed,params,a,b,c,inner_folds,mode,**kw):
        calls.append((mode,set(a.index)))
        return Estimator(mode,a.index)
    monkeypatch.setattr(calibration,"fit_policy",fit)
    selected,_,table,evidence=choose_calibration("random_forest",None,42,{},x,y,g,
        row_indices=np.arange(n),reserved_indices=np.arange(n,n+10),inner_folds=3,
        objective="balanced_accuracy",row_context=(),policy=policy())
    assert selected=="spatial_sigmoid" and evidence["calibration_selected"]==selected
    assert len(calls)==6 and set(table.row_index)==set(range(n))
    assert [r for m,r in calls if m=="legacy"]==[r for m,r in calls if m=="spatial_sigmoid"]


def test_four_trial_refinement_exports_metrics_and_resumes(tmp_path,monkeypatch):
    pytest.importorskip("optuna")
    from lithiumscope.resources import manager
    monkeypatch.setattr(manager,"estimator_thread_scope",lambda:nullcontext())
    n=48
    y=pd.Series(np.tile([0,0,0,1],n//4))
    li=np.where(y,20.,5.)
    x=pd.DataFrame({"signal":li+np.random.default_rng(2).normal(0,2,n)})
    groups=pd.Series(np.repeat(np.arange(12),4))
    splits=list(GroupKFold(3).split(x,y,groups))
    c=tuple((i,i,int(groups.iloc[i])) for i in range(n))
    p=dict(policy(),trials=4)
    fits=[]
    class TinyTree(DecisionTreeClassifier):
        def fit(self,X,y,sample_weight=None,check_input=True):
            fits.append(tuple(X.index))
            return super().fit(X,y,sample_weight=sample_weight,check_input=check_input)
    def factory(params):
        return TinyTree(max_depth=2,random_state=42)
    kwargs=dict(n_trials=4,random_seed=42,progress_callback=None,storage_path=tmp_path/"search.db",
        study_name="refinement_test",lithium_values=li,label_quantile=.75,fixed_threshold_ppm=10.,
        groups=groups,row_context=c,policy=p)
    first=optimize_refinement(factory,search_space,x,y,splits,**kwargs)
    assert len(fits)==12
    table=pd.read_csv(tmp_path/"search_treatment_trials.csv")
    assert len(table)==4 and table.state.eq("COMPLETE").all()
    assert table.iloc[0].spectral_treatment=="v4_deduplicated"
    assert len(table[["population_treatment","spectral_treatment"]].drop_duplicates())==4
    assert np.allclose(table.objective_mean,table[["inner_1_objective","inner_2_objective","inner_3_objective"]].mean(axis=1))
    assert np.allclose(table.roc_auc_mean,table[["inner_1_auc","inner_2_auc","inner_3_auc"]].mean(axis=1))
    second=optimize_refinement(factory,search_space,x,y,splits,**kwargs)
    assert second==first and len(fits)==12


def test_paired_oof_rejects_changed_labels_partitions_and_qa():
    n=4
    source=pd.DataFrame({"sample_id":list("abcd"),"Li_icpms":[5.,20.,5.,20.]})
    data=SimpleNamespace(groups=pd.Series(["a","a","b","b"]),fold_ids=pd.Series([1,1,2,2]),
        y=pd.Series([0,1,0,1]),quality_mask=np.array([True,True,False,True]),
        scientific_folds=[SimpleNamespace(label_threshold_ppm=10.),SimpleNamespace(label_threshold_ppm=10.)])
    table=pd.DataFrame({"row_position":range(n),"sample_id":source.sample_id,"spatial_group":data.groups,
        "outer_fold":data.fold_ids,"y_true":data.y,"eligible_for_training":data.quality_mask,
        "li_ppm":source.Li_icpms,"label_threshold_ppm":[10.]*n,"prospectivity_score":[.1,.9,.2,.8]})
    check_oof_identity(table,source,data)
    for column,value in (("outer_fold",2),("y_true",1),("eligible_for_training",False),("label_threshold_ppm",15.)):
        altered=table.copy();altered.loc[0,column]=value
        with pytest.raises(ValueError,match="identity"):
            check_oof_identity(altered,source,data)
    records=[dict(fold=1,train_indices=[2,3],test_indices=[0,1],label_threshold_ppm=10.,n_train=2)]
    assert partition_identity(records)==[dict(fold=1,train_indices=[2,3],test_indices=[0,1],label_threshold_ppm=10.)]


def test_decision_is_not_a_promotion_gate():
    p=policy()
    original=pd.DataFrame({"roc_auc_mean":[.623,.620],"average_precision_mean":[.388,.396],
        "brier_score_mean":[.193,.188],"gap_roc_auc_mean":[.31,.30]})
    candidate=SimpleNamespace(roc_auc_mean=.66,average_precision_mean=.41,brier_score_mean=.18,gap_roc_auc_mean=.19)
    historical=dict(reference_auc=.627,candidate_auc=.65,reference_ap=.37,candidate_ap=.38,
        reference_brier=.185,candidate_brier=.18)
    answer=decision(candidate,original,historical,p)
    assert answer["recommendation"]=="review_refined_candidate" and not answer["promotion_authorized"]
    candidate.gap_roc_auc_mean=.4
    assert decision(candidate,original,historical,p)["recommendation"]=="retain_previous_reference_pending_review"


def test_failure_state_guard_keeps_run_resumable():
    from lithiumscope.model_2.fine_tuning.execution import refinement_state_guard
    from lithiumscope.core.states import RunState
    states=[]
    ctx=SimpleNamespace(tracker=SimpleNamespace(set_state=lambda state,**kw:states.append(state)))
    with pytest.raises(ValueError):
        with refinement_state_guard(ctx):
            raise ValueError("changed evidence")
    assert states==[RunState.PARTIAL]
