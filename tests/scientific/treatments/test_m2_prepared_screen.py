import numpy as np
import pandas as pd
import pytest
from types import SimpleNamespace

from lithiumscope.experiments.generalization.targeted_m2.decisions import structural_decision,probe_decisions
from lithiumscope.experiments.generalization.targeted_m2.probe import ARMS,MAX_FITS,run_probes
from lithiumscope.experiments.generalization.targeted_m2.statistics import _ratio,_share,_signal


def test_structural_decisions_distinguish_retention_and_balance():
    rows=pd.DataFrame({"real_retention":[1.],"site_retention":[1.],"group_retention":[1.],
        "weighted_class_ratio":[.5],"minority_ratio_before":[.3],
        "group_share_before":[.22],"group_share_after":[.06],"site_share_before":[.03],"site_share_after":[.02]})
    assert structural_decision("population","group_weighted",rows)[0]=="recommended"
    assert structural_decision("population","smote_group",rows)[0]=="conditional"
    rows.loc[0,"site_retention"]=.5
    assert structural_decision("population","undersample",rows)[0]=="discarded"


def test_statistical_metrics():
    assert _ratio([3,9])==pytest.approx(1/3)
    assert _share(np.array([1.,2.,1.]),["a","b","b"])==.75
    assert _signal(np.array([[0.],[1.],[2.],[3.]]),np.array([0,0,1,1]))==.5


def test_budget_hard_limit():
    assert len(ARMS)*3==MAX_FITS==12
    with pytest.raises(ValueError,match="budget"):
        run_probes(SimpleNamespace(partitions={0:[None]*5}),pd.DataFrame())


def test_probe_only_uses_final_inner_and_never_more_than_12():
    parts=[SimpleNamespace(inner=i,fit=np.arange(8),reserved=np.arange(8,12),threshold=1.) for i in range(4)]
    labels=np.tile([0,1],6)
    x=np.arange(24,dtype=float).reshape(12,2)
    calls=[]
    def arrays(part,pop,rep):
        assert part.inner in (1,2,3)
        calls.append((part.inner,pop,rep))
        return x[:8],labels[:8],np.ones(8),x[:8],x[8:],{}
    cohort=SimpleNamespace(partitions={0:parts,1:[None]},arrays=arrays,
        labels=lambda pos,t:labels[pos],cache={})
    metrics=pd.DataFrame([{"outer_fold":0,"inner_fold":i,"kind":k,"arm":a,"state":"ok"}
        for i in (1,2,3) for k,aa in (("population",{"reference","site_group_weighted","smote_group"}),("features",{"v4","kbest48"})) for a in aa])
    result=run_probes(cohort,metrics)
    assert len(calls)==len(result)==12 and result.fits_attempted.sum()==12
    assert result.state.eq("ok").all()


def test_dispatch_preserves_existing_menu(monkeypatch,tmp_path):
    from lithiumscope.experiments.generalization import screen
    from lithiumscope.experiments.generalization.targeted_m2 import runner
    monkeypatch.setattr(screen,"load_config",lambda group:{"training":{"targeted_preparation":{"enabled":True}}})
    monkeypatch.setattr(screen,"prepare_version",lambda *args,**kw:pytest.fail("Unexpected rebuild"))
    monkeypatch.setattr(runner,"run_targeted_screen",lambda *args,**kw:tmp_path)
    assert screen.run_screen("model_2",tmp_path/"source.csv",all_families=True)==tmp_path
