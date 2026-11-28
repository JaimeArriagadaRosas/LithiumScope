"""Apply the original strict guards; recommendations are not production approvals."""
import pandas as pd

from ..evaluation.metrics import measures,summarize
from .experiments import COMBINED

ARMS={"random_forest":("reference","without_categories","ilr_oxides",COMBINED),
      "svm":("reference","ilr_oxides")}


def guard(m,ref):
    return (m["rmse"]<ref["rmse"] and m["mae"]<=ref["mae"]
            and m["negative_predictions"]==0 and m["tail_rows"]>0
            and m["tail_rmse"]<=ref["tail_rmse"]
            and abs(m["tail_bias"])<=abs(ref["tail_bias"]))


def paired(candidate,control,keys):
    a,b=candidate.set_index(keys,verify_integrity=True).sort_index(),control.set_index(keys,verify_integrity=True).sort_index()
    if not a.index.equals(b.index) or not a.actual.equals(b.actual):
        raise ValueError("Treatment comparison does not share exact observations")
    return measures(a),measures(b)


def review(spatial,expected_folds=5):
    selection,selected=[],[]
    for family,arms in ARMS.items():
        family_rows=spatial.loc[spatial.algorithm.eq(family)]
        for fold in range(1,expected_folds+1):
            subset=family_rows.loc[family_rows.outer_fold.eq(fold)]
            inner=subset.loc[subset.inner_fold.gt(0)]
            reference=inner.loc[inner.arm.eq("reference")]
            if set(reference.inner_fold)!=set(range(1,expected_folds+1)):
                raise ValueError("Incomplete inner reference")
            choices=[]
            for arm in arms:
                rows=inner.loc[inner.arm.eq(arm)]
                m,ref=paired(rows,reference,["row_id","inner_fold"])
                passed=arm=="reference" or guard(m,ref)
                if passed:
                    choices.append((m["rmse"],arms.index(arm),arm))
                selection.append({"algorithm":family,"outer_fold":fold,"arm":arm,
                                  **m,"eligible":passed})
            chosen=min(choices)[2]
            for record in selection[-len(arms):]:
                record["selected"]=record["arm"]==chosen
            selected.append(subset.loc[subset.inner_fold.eq(0)&subset.arm.eq(chosen)]
                            .assign(arm="selected_inner",selected_arm=chosen))
    outer=spatial.loc[spatial.inner_fold.eq(0)]
    outer=pd.concat([outer,*selected],ignore_index=True)
    summary,segments=summarize(outer)
    selection=pd.DataFrame(selection)
    decisions=[]
    for family,arms in ARMS.items():
        ctrl=outer.loc[outer.algorithm.eq(family)&outer.arm.eq("reference")]
        for arm in arms[1:]:
            rows=outer.loc[outer.algorithm.eq(family)&outer.arm.eq(arm)]
            m,ref=paired(rows,ctrl,["row_id","outer_fold"])
            wins=0
            for fold in range(1,expected_folds+1):
                a,b=paired(rows.loc[rows.outer_fold.eq(fold)],ctrl.loc[ctrl.outer_fold.eq(fold)],
                           ["row_id","outer_fold"])
                wins+=a["rmse"]<b["rmse"]
            inner_pass=int(selection.loc[selection.algorithm.eq(family)&selection.arm.eq(arm),"eligible"].sum())
            outer_pass=guard(m,ref)
            # Additional descriptive stability screen, not retrospective relaxation.
            recommendation="candidate_for_integration_review" if outer_pass and inner_pass>=3 and wins>=3 else "retain_control_no_promotion"
            decisions.append({"algorithm":family,"arm":arm,"inner_guards_passed_folds":inner_pass,
                              "outer_rmse_wins":wins,"outer_guards_passed":bool(outer_pass),
                              "delta_rmse":m["rmse"]-ref["rmse"],"delta_mae":m["mae"]-ref["mae"],
                              "delta_tail_rmse":m["tail_rmse"]-ref["tail_rmse"],
                              "delta_abs_tail_bias":abs(m["tail_bias"])-abs(ref["tail_bias"]),
                              "recommendation":recommendation,"approved_for_production":False})
    return selection,outer,summary,segments,pd.DataFrame(decisions)


def sensitivity_report(new,archived):
    rows=[]
    if new.empty:
        return pd.DataFrame(columns=["outer_fold","arm","rows","purged_rmse","full_rmse","delta_rmse"])
    for (fold,arm),subset in new.groupby(["outer_fold","arm"]):
        reference=archived.loc[archived.algorithm.eq("random_forest")&archived.arm.eq(arm)
                    &archived.outer_fold.eq(fold)&archived.inner_fold.eq(0)]
        m,ref=paired(subset,reference,["row_id","outer_fold"])
        rows.append({"outer_fold":int(fold),"arm":arm,"rows":m["rows"],
                     **{"purged_"+k:v for k,v in m.items()},
                     **{"full_"+k:v for k,v in ref.items()},
                     "delta_rmse":m["rmse"]-ref["rmse"],
                     "independence_certified":False})
    result=pd.DataFrame(rows)
    control=result.loc[result.arm.eq("reference"),["outer_fold","purged_rmse","purged_mae","purged_tail_rmse","purged_tail_bias"]]
    result=result.merge(control,on="outer_fold",suffixes=("","_control"),how="left",validate="many_to_one")
    result["delta_purged_rmse_vs_control"]=result.purged_rmse-result.purged_rmse_control
    result["delta_purged_mae_vs_control"]=result.purged_mae-result.purged_mae_control
    result["delta_purged_tail_rmse_vs_control"]=result.purged_tail_rmse-result.purged_tail_rmse_control
    result["delta_purged_abs_tail_bias_vs_control"]=result.purged_tail_bias.abs()-result.purged_tail_bias_control.abs()
    return result
