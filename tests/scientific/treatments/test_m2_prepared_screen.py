import numpy as np
import pandas as pd
import pytest
from types import SimpleNamespace

from lithiumscope.experiments.generalization.targeted_m2.fit import Arm,base_arms,fit_arrays
from lithiumscope.experiments.generalization.targeted_m2.selection import combinations,rank_inner,run_inner


def test_combinations_are_bounded_and_selected_only_from_inner():
    rows=[]
    for i,arm in enumerate(base_arms()):
        for inner in (1,2,3):
            rows.append({**arm.record(),"inner_fold":inner,"state":"ok","roc_auc":.6+i*.001,
                "ap":.4,"auc_gap":.1})
    ranking=rank_inner(rows,3)
    assert len(ranking)==17
    extra=combinations(ranking)
    assert len(extra)==5
    assert all(a.population!="reference" and a.representation!="v4" for a in extra)
    assert extra[-1].regularized
    rows[0]["state"]="failed"
    assert Arm() not in [r[0] for r in rank_inner(rows,3)]


def test_selection_never_fits_on_outer_partition():
    parts=[SimpleNamespace(inner=i) for i in range(4)]
    cohort=SimpleNamespace(ready=lambda *args:True)
    calls=[]
    def evaluate(cohort,part,algorithm,arm,device,seed):
        assert part.inner!=0
        calls.append((arm.name,part.inner))
        return {"roc_auc":.6,"ap":.4,"auc_gap":.1},None,None
    rows,ranking=run_inner(cohort,parts,"random_forest",None,42,evaluate,lambda *args:None)
    assert len(rows)==66 and len(calls)==66 and len(ranking)==22


def test_weighted_probe_uses_real_train_for_metrics():
    rng=np.random.default_rng(43)
    x=rng.normal(size=(32,5))
    y=np.tile([0,1],16)
    valid=rng.normal(size=(8,5))
    truth=np.tile([0,1],4)
    augmented=np.vstack([x,x[:4]])
    labels=np.r_[y,y[:4]]
    arrays=(augmented,labels,np.ones(len(labels)),x,valid,{"generated":np.r_[np.zeros(32,bool),np.ones(4,bool)]})
    result,scores=fit_arrays("random_forest",Arm("oversample"),None,42,arrays,y,truth)
    assert result["real_train"]==32 and result["fit_rows"]==36 and result["generated"]==4
    assert len(scores)==8 and np.isfinite(scores).all()
    assert result["auc_gap"]==pytest.approx(result["train_roc_auc"]-result["roc_auc"])


def test_existing_screen_dispatches_prepared_m2(monkeypatch,tmp_path):
    from lithiumscope.experiments.generalization import screen
    from lithiumscope.experiments.generalization.targeted_m2 import runner
    monkeypatch.setattr(screen,"load_config",lambda group:{"training":{"targeted_preparation":{"enabled":True}}})
    def unexpected(*args,**kwargs):
        pytest.fail("Do not reconstruct a prepared M2 cohort")
    monkeypatch.setattr(screen,"prepare_version",unexpected)
    calls=[]
    def target(source,**kwargs):
        calls.append((source,kwargs))
        return tmp_path
    monkeypatch.setattr(runner,"run_targeted_screen",target)
    assert screen.run_screen("model_2",tmp_path/"source.csv",all_families=True)==tmp_path
    assert calls[0][1]["all_families"] is True


def test_checkpoint_does_not_reuse_partial_or_tampered_result(tmp_path):
    from lithiumscope.experiments.generalization.targeted_m2.runner import _checkpoint
    from lithiumscope.core.reproducibility import canonical_json_hash
    from lithiumscope.results.atomic_exports import write_json
    path=tmp_path/"checkpoint.json"
    result={"state":"complete","inner":[]}
    write_json(path,{"key":"id","digest":canonical_json_hash(result),"result":result})
    assert _checkpoint(path,"id")==result
    assert _checkpoint(path,"other") is None
    write_json(path,{"key":"id","digest":canonical_json_hash(result),"result":{"state":"partial"}})
    assert _checkpoint(path,"id") is None
