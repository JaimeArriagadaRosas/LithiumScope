"""Paired regression evidence, selection restricted to inner validation."""
import numpy as np
import pandas as pd
from sklearn.metrics import r2_score

from ..preparation.variants import VARIANTS


def metrics(actual,pred):
    y,p=np.asarray(actual,float),np.asarray(pred,float)
    if len(y)!=len(p) or not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("Invalid regression predictions")
    if not len(y):
        return {"rows":0,"rmse":None,"mae":None,"r2":None,"bias":None,"negative_predictions":0}
    err=p-y
    return {"rows":len(y),"rmse":float(np.sqrt(np.mean(err**2))),"mae":float(np.mean(abs(err))),
            "r2":float(r2_score(y,p)) if len(y)>1 and np.ptp(y)>0 else None,
            "bias":float(np.mean(err)),"negative_predictions":int((p<0).sum())}


def measures(rows):
    overall=metrics(rows.actual,rows.prediction)
    tail=rows.loc[rows.actual.gt(40)]
    extreme=rows.loc[rows.actual.gt(696)]
    return {**overall,**{"tail_"+k:v for k,v in metrics(tail.actual,tail.prediction).items()},
            **{"extreme_"+k:v for k,v in metrics(extreme.actual,extreme.prediction).items()}}


def choose_inner(rows, expected_folds):
    """Strict pooled RMSE improvement, MAE and upper-tail guards; no TEST access."""
    records=[]
    if rows.empty or not rows.inner_fold.gt(0).all():
        raise ValueError("Selection requires only inner-validation predictions")
    scores={}
    for arm,subset in rows.groupby("arm",sort=False):
        if set(subset.inner_fold)!=set(range(1,expected_folds+1)) or subset.row_id.duplicated().any():
            continue
        scores[arm]=measures(subset)
    if "reference" not in scores:
        raise ValueError("Inner reference incomplete")
    reference=rows.loc[rows.arm.eq("reference")].set_index("row_id").sort_index()
    control=scores["reference"]
    admitted=["reference"]
    for arm in VARIANTS:
        if arm not in scores:
            records.append({"arm":arm,"eligible":False,"reason":"incomplete_inner"})
            continue
        other=rows.loc[rows.arm.eq(arm)].set_index("row_id").sort_index()
        if not other[["actual","inner_fold"]].equals(reference[["actual","inner_fold"]]):
            raise ValueError("Inner predictions are not paired")
        m=scores[arm]
        guard=(m["rmse"]<control["rmse"] and m["mae"]<=control["mae"]
               and m["negative_predictions"]==0 and m["tail_rows"]>0
               and m["tail_rmse"]<=control["tail_rmse"]
               and abs(m["tail_bias"])<=abs(control["tail_bias"]))
        if arm!="reference" and guard:
            admitted.append(arm)
        records.append({"arm":arm,**m,"eligible":arm=="reference" or guard,
                        "reason":"reference" if arm=="reference" else "guards_passed" if guard else "guards_not_passed"})
    chosen=min(admitted,key=lambda a:(scores[a]["rmse"],VARIANTS.index(a)))
    for row in records:
        row["selected"]=row["arm"]==chosen
    return chosen,records


def summarize(outer):
    if outer.empty:
        return pd.DataFrame(),pd.DataFrame()
    summary,segments=[],[]
    for (algorithm,arm),rows in outer.groupby(["algorithm","arm"],sort=False):
        if rows.row_id.duplicated().any():
            raise ValueError("Duplicated outer prediction identity")
        folds=[metrics(b.actual,b.prediction)["rmse"] for _,b in rows.groupby("outer_fold")]
        summary.append({"algorithm":algorithm,"arm":arm,**measures(rows),"folds":len(folds),
                        "rmse_fold_mean":float(np.mean(folds)),"rmse_fold_std":float(np.std(folds))})
        bands=pd.cut(rows.actual,[-np.inf,0,5,10,20,40,60,80,100,126.12,696,np.inf])
        for kind,values in (("source",rows.source),("concentration",bands),("fold",rows.outer_fold)):
            for label,block in rows.groupby(values,observed=True):
                segments.append({"algorithm":algorithm,"arm":arm,"segment":kind,"value":str(label),
                                 **measures(block)})
    return pd.DataFrame(summary),pd.DataFrame(segments)


def paired_fold_deltas(segments):
    if segments.empty:
        return pd.DataFrame()
    folds=segments.loc[segments.segment.eq("fold")].copy()
    keys=["algorithm","value"]
    names=["rmse","mae","bias","tail_rmse","tail_bias","extreme_rmse"]
    reference=folds.loc[folds.arm.eq("reference"),keys+names]
    compared=folds.merge(reference,on=keys,suffixes=("","_reference"),how="left",validate="many_to_one")
    for name in names:
        compared["delta_"+name]=compared[name]-compared[name+"_reference"]
    return compared
