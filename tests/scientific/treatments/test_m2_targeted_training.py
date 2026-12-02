"""Bounded regression checks for reviewed M2 production integration."""
from types import SimpleNamespace
from copy import deepcopy

import numpy as np
import pandas as pd
import pytest
from sklearn.base import clone
from sklearn.model_selection import GroupKFold
from threadpoolctl import threadpool_limits

from lithiumscope.model_2.training.preprocessing.population_treatment import (
    PROFILE,SiteGroupPipeline,row_context,fit_weights,fitted_population_evidence)
from lithiumscope.model_2.training.preprocessing.spectral_treatment import fitted_spectral_evidence
from lithiumscope.model_2.training.factory import create_model,get_algorithm
from lithiumscope.model_2.training.optimization.search_policy import parameter_space_for
from lithiumscope.model_2.training.optimization.treatment_sampler import make_sampler

FAMILIES={"random_forest":{"n_estimators":2},"extra_trees":{"n_estimators":2},
    "hist_gradient_boosting":{"max_iter":2,"min_samples_leaf":2},
    "xgboost":{"n_estimators":2,"max_depth":2},"catboost":{"iterations":2,"depth":2},
    "svm_rbf":{"C":.5}}
DEVICE=SimpleNamespace(accelerator="cpu",xgboost_cuda_available=False,catboost_gpu_available=False)


def cohort():
    from lithiumscope.model_2.preparation.targeted.treatments import ALIASES
    base=[f"f{i}" for i in range(158)]+[a.replace("nir_swir22_nd_","nbr_") for a in ALIASES]
    x=pd.DataFrame(np.random.default_rng(22).normal(size=(48,164)),columns=base)
    for alias in ALIASES:
        x[alias]=x[alias.replace("nir_swir22_nd_","nbr_")]
    x.index=np.arange(48)+100
    groups=pd.Series(np.repeat(np.arange(6),8),index=x.index)
    manifest=pd.DataFrame({"latitude":np.repeat(np.arange(6),8),
        "longitude":[j//(2 if i%2 else 1) for i in range(6) for j in range(8)],
        "spatial_group":groups.to_numpy()})
    return x,np.tile([0,1],24),groups,row_context(manifest,x,groups)


def test_weights_are_normalized_fit_local_and_reference_unweighted():
    x,y,groups,c=cohort()
    w,_=fit_weights(x,c,"site_group_weighted")
    subset=x.iloc[[0,1,8,9,10,11,12]]
    local,evidence=fit_weights(subset,c,"site_group_weighted")
    assert local.mean()==pytest.approx(1.)
    assert not np.allclose(local,w[[0,1,8,9,10,11,12]])
    assert evidence["rows"]==len(subset)
    assert np.array_equal(fit_weights(subset,c,"reference")[0],np.ones(len(subset)))
    with pytest.raises(ValueError,match="row identity"):
        fit_weights(x.set_axis(np.arange(900,948)),c,"site_group_weighted")


@pytest.mark.parametrize("family",list(FAMILIES))
def test_all_families_fit_weighted_spectral_pipeline(family,tmp_path):
    if family in ("catboost","xgboost"):
        pytest.importorskip(family)
    import joblib
    x,y,groups,c=cohort()
    params={**FAMILIES[family],"population_treatment":"site_group_weighted","spectral_treatment":"v4_deduplicated"}
    model=clone(create_model(family,DEVICE,42,params,calibrated=False,row_context=c))
    with threadpool_limits(limits=1):
        model.fit(x,y)
        test=x.iloc[:4].copy().set_axis(np.arange(800,804))
        pred=model.decision_function(test) if family=="svm_rbf" else model.predict_proba(test)
        assert np.isfinite(pred).all()
        path=tmp_path/"candidate.joblib";joblib.dump(model,path)
        restored=joblib.load(path)
        after=restored.decision_function(test) if family=="svm_rbf" else restored.predict_proba(test)
        assert np.allclose(pred,after)
    assert fitted_population_evidence(model)["fitted_estimators"][0]["rows"]==len(x)
    assert fitted_spectral_evidence(model,"v4_deduplicated")["fitted_estimators"][0]["selected_count"]==164
    if family in ("random_forest","extra_trees","hist_gradient_boosting","svm_rbf"):
        assert model.named_steps["classifier"].get_params()["class_weight"] is None


def test_calibration_recomputes_weights_on_actual_fit_rows(monkeypatch):
    x,y,g,c=cohort()
    splits=list(GroupKFold(3).split(x,y,g))
    calls=[]
    original=SiteGroupPipeline.fit
    def capture(self,X,y=None,**kw):
        calls.append(tuple(X.index))
        return original(self,X,y,**kw)
    monkeypatch.setattr(SiteGroupPipeline,"fit",capture)
    model=create_model("svm_rbf",DEVICE,42,{"C":.5,"population_treatment":"site_group_weighted",
        "spectral_treatment":"v4"},calibrated=True,calibration_cv=splits,row_context=c)
    with threadpool_limits(limits=1):
        model.fit(x,y)
    assert set(calls)=={tuple(x.index[tr]) for tr,va in splits}|{tuple(x.index)}
    assert model.predict_proba(x.iloc[:2].set_axis([800,801])).shape==(2,2)


@pytest.mark.parametrize("family",list(FAMILIES))
def test_four_matched_startup_trials_within_budget(family):
    optuna=pytest.importorskip("optuna")
    space=parameter_space_for(family,get_algorithm(family),{"treatment_search_profile":PROFILE,
        "random_forest_search_profile":"regularized_v3","extra_trees_search_profile":"regularized_v2"})
    study=optuna.create_study(direction="maximize",sampler=make_sampler(42))
    study.optimize(lambda trial: float(len(space(trial))),n_trials=4)
    values=[dict(t.params) for t in study.trials]
    arms={(p.pop("population_treatment"),p.pop("spectral_treatment")) for p in values}
    assert len(arms)==4 and all(p==values[0] for p in values)
    assert "class_weight" not in values[0]


def test_targeted_profile_keeps_original_budget_and_four_treatments():
    from lithiumscope.core.configuration.loading import load_config
    from lithiumscope.model_2.validation.configuration import validate_canonical_config
    cfg=deepcopy(load_config("model_2"))
    assert cfg["optimization"]["treatment_search_profile"]==PROFILE
    assert sum(cfg["optimization"]["per_algorithm_trials"].get(a,cfg["optimization"]["n_trials"]) for a in cfg["model"]["algorithms"])==70
    assert validate_canonical_config(cfg)["status"]=="validated"
