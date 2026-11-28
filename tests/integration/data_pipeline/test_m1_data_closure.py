"""Scientific closure guards; no local evidence or production fit needed."""
import numpy as np
import pandas as pd
import pytest

from lithiumscope.experiments.data_lab.closure import bibliography,experiments,decisions
from lithiumscope.experiments.data_lab.preparation.variants import fit_variant,transform
from lithiumscope.model_1.training.preprocessing.tabular import OXIDES


def fixture(n=1000):
    x=pd.DataFrame({c:np.linspace(1,10,n) for c in OXIDES})
    x["Rock_type"]="a"
    y=pd.Series(np.linspace(1,100,n))
    groups=pd.Series(["g"+str(i//10) for i in range(n)])
    return x,y,groups,pd.Series(["GEOROC"]*n),np.ones(n,dtype=bool),OXIDES,["Rock_type"]


def test_combined_contract_preserves_rows_and_removes_categories():
    data=fixture(40)
    matrix=experiments.make_matrix(data,np.arange(30),np.arange(30,40),experiments.COMBINED)
    _,_,a,b,state=matrix
    assert len(a)==30 and len(b)==10
    assert a.columns.tolist()==b.columns.tolist()==["ilr_"+str(i) for i in range(1,10)]
    assert state["categorical"]==[]
    assert np.isfinite(a).all().all()
    assert state["missing_fill"]==fit_variant(data[0].iloc[:30],OXIDES,["Rock_type"],"ilr_oxides")["missing_fill"]


def test_purge_keeps_test_membership_and_unknown_is_not_certified():
    data=fixture()
    train,test=np.arange(800),np.arange(800,1000)
    refs=[{"text:shared"} if i<100 or i>=800 else set() if i<200 else {"text:train"}
          for i in range(1000)]
    viable,table,membership=bibliography.sensitivity_plan(refs,data,[(train,test,[])])
    assert viable[1][0].tolist()==list(range(100,800))
    assert np.array_equal(viable[1][1],test)
    assert table.loc[0,"removed_known_overlap"]==100
    assert table.loc[0,"train_unknown_reference"]==100
    assert not table.independence_certified.any()
    refs=[{"text:shared"}]*1000
    viable,table,_=bibliography.sensitivity_plan(refs,data,[(train,test,[])])
    assert not viable and not table.viable.any()


def test_reference_aliases_preserve_exact_ids_and_dois():
    assert bibliography.aliases("[10]; [20]",georoc=True)=={"georoc:10","georoc:20"}
    assert "doi:10.1234/abc" in bibliography.aliases("A. DOI: 10.1234/ABC.")
    assert bibliography.aliases("unknown")==set()
    assert bibliography.aliases("[10]",georoc=False)=={"text:[10]"}


def test_budget_is_90_plus_two_per_viable_fold(monkeypatch):
    data=fixture(60)
    plan=[(np.arange(50),np.arange(50,60),[(np.arange(40),np.arange(40,50))]*5)]*5
    matrices={(k,i,arm):"verified" for k in range(1,6) for i in range(6) for arm in ("reference","ilr_oxides")}
    monkeypatch.setattr(experiments,"make_matrix",lambda *args:"new")
    jobs=experiments.jobs(data,plan,matrices,{1:plan[0][:2],2:plan[0][:2]})
    assert len(jobs)==94
    assert sum(j[1]=="svm" for j in jobs)==60
    assert sum(j[2]==experiments.COMBINED for j in jobs)==30
    assert sum(j[0]=="publication_purge" for j in jobs)==4


def test_guard_and_pairing_reject_tail_bias_and_mismatched_rows():
    a=pd.DataFrame({"row_id":["a","b"],"actual":[10.,80.],"prediction":[10.,69.]})
    b=a.assign(prediction=[20.,70.])
    m,ref=decisions.paired(a,b,["row_id"])
    assert m["rmse"]<ref["rmse"] and not decisions.guard(m,ref)
    with pytest.raises(ValueError,match="exact observations"):
        decisions.paired(a.assign(row_id=["x","b"]),b,["row_id"])


def test_spatial_selection_cannot_be_changed_by_outer_predictions():
    rows=[]
    for algorithm,arms in decisions.ARMS.items():
        for fold in (1,2):
            for i in (0,1,2):
                for arm in arms:
                    for j,truth in enumerate([10.,80.]):
                        prediction=truth+(5 if arm=="reference" else 1 if arm=="ilr_oxides" else 8)
                        rows.append({"algorithm":algorithm,"arm":arm,"outer_fold":fold,"inner_fold":i,
                            "row_id":f"{fold}-{i}-{j}","actual":truth,"prediction":prediction,"source":"GEOROC"})
    table=pd.DataFrame(rows)
    first,*_=decisions.review(table,expected_folds=2)
    table.loc[table.inner_fold.eq(0)&table.arm.eq("ilr_oxides"),"prediction"]=999
    second,*_=decisions.review(table,expected_folds=2)
    pd.testing.assert_frame_equal(first,second)
    assert first.loc[first.selected,"arm"].eq("ilr_oxides").all()
