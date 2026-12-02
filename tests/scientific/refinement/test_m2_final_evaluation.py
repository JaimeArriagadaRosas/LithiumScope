"""Final M2 review: bounded fusion, archived membership, safe candidate selection."""
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.model_2.final_evaluation.policy import validate_final_policy
from lithiumscope.model_2.final_evaluation.geography import GeographicReference,append_coordinates,geo_inner_oof
from lithiumscope.model_2.final_evaluation.fusion import blend,learn_fusion,SpectralGeographicEstimator
from lithiumscope.model_2.final_evaluation.reference import verify_inner
from lithiumscope.model_2.final_evaluation.decision import choose_candidate
from lithiumscope.model_2.fine_tuning.policy import validate_policy


def policies():
    cfg=load_config("model_2_fine_tuning")
    return validate_final_policy(cfg),validate_policy(cfg)


def development():
    # Six separated groups; each contains both classes.
    n=24
    y=np.tile([0,0,1,1],6)
    groups=pd.Series(np.repeat([f"g{i}" for i in range(6)],4))
    coords=pd.DataFrame({"latitude":np.zeros(n),"longitude":np.arange(n)/10})
    table=pd.DataFrame({"row_index":np.arange(n),"group":groups,"inner_fold":np.repeat([3,1,2,1,2,3],4),
        "y_true":y,"score":np.tile([.45,.55,.45,.55],6)})
    manifest=coords.assign(Li_icpms=np.where(y,40.,5.))
    return table,manifest,SimpleNamespace(groups=groups)


def test_nearest_reference_averages_exact_ties_and_validates_coordinates():
    train=pd.DataFrame({"latitude":[0.,0.],"longitude":[0.,2.]})
    ref=GeographicReference().fit(train,[0,1])
    score,distance=ref.score(pd.DataFrame({"latitude":[0.,0.,0.],"longitude":[1.,0.,2.]}))
    assert score.tolist()==[.5,0.,1.]
    assert distance[0]>100_000
    with pytest.raises(ValueError):
        ref.score(pd.DataFrame({"latitude":[91.],"longitude":[0.]}))
    with pytest.raises(ValueError):
        GeographicReference().fit(train,[0,0])


def test_archived_membership_is_authoritative_and_reserved_rows_are_rejected():
    table,manifest,data=development()
    train=np.arange(len(table));reserved=np.arange(len(table),len(table)+3)
    result,frozen=verify_inner(table,manifest,data,train,reserved,20.,3)
    assert frozen.inner_count==len(table) and result.inner_fold.tolist()==table.inner_fold.tolist()
    for col,value in (("group","foreign"),("y_true",1),("inner_fold",2),("row_index",int(reserved[0]))):
        changed=table.copy();changed.loc[0,col]=value
        with pytest.raises(ValueError):
            verify_inner(changed,manifest,data,train,reserved,20.,3)
    with pytest.raises(ValueError):
        verify_inner(table,manifest,data,train,[0],20.,3)
    geographic=geo_inner_oof(manifest,result)
    assert len(geographic)==len(train) and np.isfinite(geographic.geographic_score).all()
    assert (geographic.nearest_train_m>0).all()


def test_fusion_selection_uses_only_grouped_development_and_bounded_weights():
    table,_,_=development()
    table["geographic_score"]=table.y_true
    p,cal=policies()
    train=np.arange(len(table));reserved=np.arange(len(table),len(table)+2)
    selected=learn_fusion(table,train,reserved,p,cal)
    assert selected.weight in p["geographic_weights"] and selected.weight>0
    assert len(selected.evidence["weight_trials"])==4
    assert selected.evidence["outer_test_used_for_selection"] is False
    assert np.isfinite(selected.score([.3,.7],[0.,1.])).all()
    assert 0<=selected.threshold<=1
    with pytest.raises(ValueError):
        learn_fusion(table,train,[0],p,cal)
    with pytest.raises(ValueError):
        blend([.5],[1.2],.25)


def test_hybrid_requires_coordinates_and_serialization_preserves_joint_prediction(tmp_path):
    import joblib
    from sklearn.dummy import DummyClassifier
    from lithiumscope.persistence.final_fit_contract import verify_serialized_candidate
    x=pd.DataFrame({"descriptor":[.1,.2,.3,.4]})
    coordinates=pd.DataFrame({"latitude":[0.]*4,"longitude":[0.,1.,2.,3.]})
    y=np.array([0,0,1,1])
    spectral=DummyClassifier(strategy="prior").fit(x,y)
    geo=GeographicReference().fit(coordinates,y)
    model=SpectralGeographicEstimator(spectral,geo,list(x.columns),SimpleNamespace(weight=.5,calibrator=None))
    probe=append_coordinates(x,coordinates)
    assert np.allclose(model.predict_proba(probe)[:,1],[.25,.25,.75,.75])
    with pytest.raises(ValueError,match="coordinates"):
        model.predict_proba(x)
    fusion={"coordinate_columns":["latitude","longitude"],"weight":.5}
    bundle={"estimator":model,"features":list(x.columns),"geographic_fusion":fusion}
    path=tmp_path/"hybrid.joblib";joblib.dump(bundle,path)
    restored=joblib.load(path)
    assert verify_serialized_candidate(bundle,restored,probe,model_group="model_2")["status"]=="passed"
    with pytest.raises(ValueError):
        verify_serialized_candidate(bundle,restored,x,model_group="model_2")


def test_candidate_selection_requires_real_gain_and_keeps_release_closed():
    p,_=policies()
    rows=[("original_random_forest",.623,.388,.193,.593),("original_extra_trees",.620,.396,.1886,.57),
        ("refined_random_forest",.611,.384,.193,.620),("refined_extra_trees",.623,.395,.189,.564),
        ("hybrid_extra_trees",.659,.478,.182,.639)]
    ranking=pd.DataFrame(rows,columns=["algorithm","roc_auc_mean","average_precision_mean","brier_score_mean","operating_balanced_accuracy_mean"])
    historical=pd.DataFrame([("original_release_protocol_retrained",.627,.370,.186),
        ("refined_random_forest",.626,.339,.191),("refined_extra_trees",.642,.361,.185),
        ("hybrid_extra_trees",.673,.427,.181)],columns=["algorithm","roc_auc","average_precision","brier"])
    result=choose_candidate(ranking,historical,p)
    assert result["candidate"]=="hybrid_extra_trees" and not result["promotion_authorized"]
    check=next(x for x in result["checks"] if x["algorithm"]==result["candidate"])
    assert check["integral_point_estimate_improvement"]
    ranking.loc[ranking.algorithm.eq("hybrid_extra_trees"),"brier_score_mean"]=.4
    rejected=choose_candidate(ranking,historical,p)
    assert rejected["candidate"] is None and rejected["decision"]=="retain_previous_and_revisit_data"


def test_direct_final_evaluation_does_not_replay_refinement(monkeypatch):
    from lithiumscope.model_2.fine_tuning import pipeline
    from lithiumscope.model_2.final_evaluation import pipeline as final
    from lithiumscope.runtime import preboot
    from lithiumscope.model_2.training import competition
    monkeypatch.setattr(preboot,"require_full_training_environment",lambda *_:None)
    monkeypatch.setattr(competition,"run_model_2_competition",lambda *a,**k:pytest.fail("Outer training replayed"))
    monkeypatch.setattr(final,"run_final_evaluation",lambda device,config:("final",device,config["final_evaluation"]["refined_run"]))
    result=pipeline.run_candidate_refinement("cpu")
    assert result==("final","cpu","training_20261201_203920_m0300_bb47f714")


def test_descriptive_names_preserve_historical_identity():
    from lithiumscope.model_2.representation_names import spectral_name
    assert "red-edge" in spectral_name("v4")
    assert "sin redundancias" in spectral_name("v4_deduplicated")
    assert "126" in spectral_name("v3_126")
    assert "v4" not in spectral_name("v4").lower()
