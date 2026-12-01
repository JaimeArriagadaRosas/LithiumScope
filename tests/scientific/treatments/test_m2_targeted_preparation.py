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
