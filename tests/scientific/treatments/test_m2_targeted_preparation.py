import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_2.validation.spatial import make_anchored_scientific_folds
from lithiumscope.model_2.training.preprocessing.spectral_treatment import SpectralColumns
from lithiumscope.model_2.preparation.targeted.treatments import ALIASES


def test_shared_new_groups_keep_historical_test_assignment():
    values=pd.Series([1.,9.,2.,8.,5.,6.])
    groups=pd.Series(["a","a","b","b","a","c"])
    old=[{"train_indices":[2,3],"test_indices":[0,1]},
         {"train_indices":[0,1],"test_indices":[2,3]}]
    with pytest.raises(ValueError):
        make_anchored_scientific_folds(values,groups,old,baseline_count=4,fixed_threshold_ppm=4.)
    folds=make_anchored_scientific_folds(values,groups,old,baseline_count=4,fixed_threshold_ppm=4.,allow_existing_groups=True)
    assert 4 in folds[0].test_idx
    assert 4 not in folds[0].train_idx
    assert set(folds[0].test_idx[:2])=={0,1}
    assert set(folds[1].test_idx[:2])=={2,3}


def test_dedup_keeps_170_input_contract():
    columns=[f"f{i}" for i in range(164)]+list(ALIASES)
    x=pd.DataFrame(np.ones((4,170)),columns=columns)
    op=SpectralColumns("v4_deduplicated").fit(x)
    assert op.transform(x).shape==(4,164)
    with pytest.raises(ValueError):
        op.transform(x.iloc[:,:164])


def test_gard_trace_foreign_key(tmp_path):
    from lithiumscope.experiments.data_lab.source_studies.m2_public_intake import gard_subset
    sample,trace=tmp_path/"sample.csv",tmp_path/"trace.csv"
    pd.DataFrame({"sample_id":[1,2,3],"trace_id":[10,10,20],"latitude":[-25.,-26.,0.],
        "longitude":[-67.,-68.,0.],"material":["rock"]*3}).to_csv(sample,index=False)
    pd.DataFrame({"trace_id":[10,20],"li_ppm":[18.,30.]}).to_csv(trace,index=False)
    history=pd.DataFrame({"latitude":[-30.,-20.],"longitude":[-70.,-65.]})
    result=gard_subset(sample,trace,history)
    assert result.li_ppm.tolist()==[18.,18.]
    assert result.sample_id.astype(int).tolist()==[1,2]


def test_site_treatments_exclude_heldout_and_qa_failed():
    from lithiumscope.model_2.preparation.targeted.treatments import train_site_plan
    manifest=pd.DataFrame({"sample_id":["a","b","c","d"],"latitude":[-25.]*4,
        "longitude":[-67.]*4,"Li_icpms":[10.,30.,100.,400.]})
    frame=pd.DataFrame({"Li_icpms":manifest.Li_icpms,"spatial_group":["g"]*4,"f":[1.]*4})
    quality=pd.DataFrame({"train_eligible":[True,True,False,True]})
    plan=train_site_plan(manifest,frame,quality,[0,1,2],fold=1,inner=1,threshold=21.6)
    assert plan.position.tolist()==[0,1]
    assert plan.site_median_ppm.tolist()==[20.,20.]
    assert plan.site_weight.sum()==1.
    assert plan.aggregate_selected.sum()==1


def test_training_prepares_automatically_when_data_not_ready(monkeypatch,tmp_path):
    from lithiumscope.model_2.preparation.targeted import runner
    source=tmp_path/"historical.csv"
    prepared=tmp_path/"treated"
    calls=[]
    def prepare(source_arg,*,cfg):
        calls.append((source_arg,cfg))
        return "complete",{"prepared_path":str(prepared),"reused":False}
    monkeypatch.setattr(runner,"run",prepare)
    config={"training":{}}
    assert runner.ensure_training_data(source,config)==prepared
    assert calls==[(source,config)]


def test_existing_treated_data_reused_without_running_eda(monkeypatch,tmp_path):
    from lithiumscope.model_2.preparation.targeted import runner
    ready=tmp_path/"treated"
    ready.mkdir()
    (ready/"manifest.json").write_text('{"rows":706}',encoding="utf-8")
    monkeypatch.setattr(runner,"require_ready",lambda *args:ready)
    def unexpected(*args,**kwargs):
        pytest.fail("Existing data must not rerun EDA")
    monkeypatch.setattr(runner,"inputs",unexpected)
    state,record=runner.run(tmp_path/"source.csv",cfg={})
    assert state=="complete" and record["reused"]
    assert runner.ensure_training_data(tmp_path/"source.csv",{})==ready


def test_training_changes_do_not_invalidate_prepared_data():
    from lithiumscope.model_2.preparation.targeted.evidence import preparation_config
    from copy import deepcopy
    cfg={"training":{},"imagery":{},"quality_training":{},"validation":{},
         "model":{"random_seed":42,"high_lithium_quantile":.75,"algorithms":["xgboost"]},
         "optimization":{"n_trials":10}}
    new=deepcopy(cfg)
    new["optimization"]["n_trials"]=50
    new["model"]["algorithms"]=["catboost"]
    assert preparation_config(cfg)==preparation_config(new)
    new["model"]["high_lithium_quantile"]=.8
    assert preparation_config(cfg)!=preparation_config(new)


def test_training_does_not_continue_after_failed_preparation(monkeypatch,tmp_path):
    from lithiumscope.model_2.preparation.targeted import runner
    monkeypatch.setattr(runner,"run",lambda *args,**kwargs:("partial",{}))
    with pytest.raises(RuntimeError,match="No fue posible preparar"):
        runner.ensure_training_data(tmp_path/"source.csv",{})


def test_population_treatments_materialize_without_heldout_parents():
    from lithiumscope.model_2.preparation.targeted.population_arms import materialize
    from lithiumscope.model_2.preparation.targeted.treatments import train_site_plan
    n=14
    manifest=pd.DataFrame({"sample_id":[str(i) for i in range(n)],"latitude":np.arange(n)/100-25.,
        "longitude":np.arange(n)/100-67.,"Li_icpms":[10.]*8+[35.]*4+[10.,35.]})
    frame=pd.DataFrame({"Li_icpms":manifest.Li_icpms,"spatial_group":["a"]*12+["b"]*2,
                       "f":np.arange(n,dtype=float),"g":np.arange(n,dtype=float)**2})
    quality=pd.DataFrame({"train_eligible":[True]*n})
    plan=train_site_plan(manifest,frame,quality,np.arange(12),fold=1,inner=1,threshold=21.6)
    policy={"minority_ratio":.75,"max_synthetic_fraction":.25,"max_parent_uses":4}
    for arm in ("reference","class_weighted","group_weighted","site_median","group_capped",
                "undersample","oversample","smote_group"):
        result=materialize(frame,plan,arm,policy,42)
        assert set(result["parent_a"])<=set(range(12))
        assert set(result["parent_b"])<=set(range(12))
        assert set(result["y"])=={0,1}
        assert np.isfinite(result["x"]).all()
    result=materialize(frame,plan,"smote_group",policy,42)
    assert result["generated"].sum()==2
    assert np.all(result["parent_a"][result["generated"]]!=result["parent_b"][result["generated"]])


def test_feature_transforms_reproduce_actual_prepared_matrix():
    from lithiumscope.model_2.preparation.targeted.feature_arms import transform_data,apply_transform
    rng=np.random.default_rng(42)
    columns=[f"f{i}" for i in range(164)]+list(ALIASES)
    x=pd.DataFrame(rng.normal(size=(30,170)),columns=columns)
    y=np.r_[np.zeros(20,int),np.ones(10,int)]
    for arm in ("v4","v4_deduplicated","v3_126","correlation_filter","kbest48","pca48","ndre_robust"):
        record=transform_data(x,y,arm,42)
        assert np.allclose(record["x"],apply_transform(record,x))
    assert transform_data(x,y,"v4_deduplicated",42)["x"].shape==(30,164)


def test_directed_acquisition_avoids_dense_historical_groups():
    from lithiumscope.model_2.preparation.targeted.balance import directed_priority
    historical=pd.DataFrame({"latitude":np.arange(12)/100-25.,"longitude":np.arange(12)/100-67.,
       "Li_icpms":[10.]*10+[35.,35.],"spatial_group":["dense"]*10+["sparse","other"]})
    ready=pd.DataFrame({"group":["dense","sparse","new"],"latitude":[-25.,-25.,-30.],
        "longitude":[-67.,-68.,-69.],
        "fixed_positive_21_6":[True,True,True],"nearest_historical_m":[6000,6000,6000],
        "source_key":["a"]*3,"source_row":[0,1,2],"source_publication":["x","y","z"]})
    result=directed_priority(ready,historical,{})
    assert result.loc[0,"priority_decision"]=="already_dense_historical_group"
    assert result.loc[2,"priority_rank"]<result.loc[1,"priority_rank"]


def test_preventive_artifacts_are_materialized_and_partition_checked(tmp_path):
    from lithiumscope.model_2.preparation.targeted.preventive import prepare_alternatives,load_alternative
    from lithiumscope.model_2.preparation.targeted.treatments import train_site_plan
    n=20
    rng=np.random.default_rng(42)
    manifest=pd.DataFrame({"sample_id":[str(i) for i in range(n)],"latitude":np.arange(n)/100-25.,
        "longitude":np.arange(n)/100-67.,"Li_icpms":[10.]*10+[35.]*6+[10.,35.,10.,35.]})
    features=[f"f{i}" for i in range(164)]+list(ALIASES)
    frame=pd.concat([pd.DataFrame({"Li_icpms":manifest.Li_icpms,"spatial_group":["g"]*n}),
                     pd.DataFrame(rng.normal(size=(n,170)),columns=features)],axis=1)
    quality=pd.DataFrame({"train_eligible":[True]*n})
    positions=np.arange(16)
    plan=train_site_plan(manifest,frame,quality,positions,fold=1,inner=1,threshold=21.6)
    cfg={"training":{"targeted_preparation":{}},"model":{"random_seed":42}}
    result=prepare_alternatives(tmp_path,frame,plan,cfg)
    assert result["partitions"]==1 and result["complete"]==17
    loaded=load_alternative(tmp_path,1,1,"population","smote_group",positions)
    assert np.isin(loaded["parent_a"],positions).all()
    with pytest.raises(ValueError,match="partition differs"):
        load_alternative(tmp_path,1,1,"population","smote_group",np.arange(1,17))


def test_directed_acquisition_has_no_global_site_budget():
    from lithiumscope.model_2.preparation.targeted.balance import directed_priority
    historical=pd.DataFrame({"latitude":[-25.,-26.],"longitude":[-67.,-68.],
        "Li_icpms":[10.,35.],"spatial_group":["old_a","old_b"]})
    n=125
    ready=pd.DataFrame({"group":[f"new_{i}" for i in range(n)],
        "latitude":-30.+np.arange(n)*.03,"longitude":-70.,
        "fixed_positive_21_6":np.arange(n)%2==0,"nearest_historical_m":6000.,
        "source_key":"georoc","source_row":np.arange(n),
        "source_publication":[f"pub_{i}" for i in range(n)]})
    result=directed_priority(ready,historical,{})
    assert result.priority_decision.eq("priority_eligible").sum()==n


def test_directed_acquisition_checks_real_coordinate_separation():
    from lithiumscope.model_2.preparation.targeted.balance import directed_priority
    historical=pd.DataFrame({"latitude":[-25.,-26.],"longitude":[-67.,-68.],
        "Li_icpms":[10.,35.],"spatial_group":["old_a","old_b"]})
    # Both candidates must be in the same latitude stratum so distance to history
    # breaks the priority tie, rather than coverage of the neighboring stratum.
    ready=pd.DataFrame({"group":["new_a","new_b"],"latitude":[-30.01,-30.011],
        "longitude":[-70.,-70.],"fixed_positive_21_6":[True,True],
        "nearest_historical_m":[9000.,8000.],"source_key":"georoc",
        "source_row":[0,1],"source_publication":["a","b"]})
    result=directed_priority(ready,historical,{})
    assert result.loc[0,"priority_decision"]=="priority_eligible"
    assert result.loc[1,"priority_decision"]=="within_1km_of_selected_site"
    # Across a latitude boundary, priority can reverse, but isolation still holds.
    boundary=ready.assign(latitude=[-30.,-30.001])
    result=directed_priority(boundary,historical,{})
    assert result.loc[1,"priority_decision"]=="priority_eligible"
    assert result.loc[0,"priority_decision"]=="within_1km_of_selected_site"
    with pytest.raises(ValueError,match="longitude"):
        directed_priority(ready.drop(columns="longitude"),historical,{})
