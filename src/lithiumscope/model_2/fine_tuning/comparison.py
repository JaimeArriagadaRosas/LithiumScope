"""Paired comparison with previous RF/ET, geographic and historical release evidence."""
import numpy as np
import pandas as pd
from lithiumscope.core.scientific.evaluation.classification_metrics import classification_metrics
from lithiumscope.model_2.diagnostics.paired_uncertainty import bootstrap_paired_groups
from lithiumscope.results.atomic_exports import write_json,write_table
from .reference import REFERENCES,FAMILIES,verify_seal,oof_path,check_oof_identity


def _paired(table,mask):
    return table.loc[mask,["row_position","spatial_group","y_true","prospectivity_score"]].rename(
        columns={"row_position":"sample_index","prospectivity_score":"score"})


def decision(candidate,original,historical,policy):
    strongest={"auc":float(original.roc_auc_mean.max()),"ap":float(original.average_precision_mean.max()),
        "brier":float(original.brier_score_mean.min()),"gap":float(original.gap_roc_auc_mean.min())}
    flags={"auc_goal":bool(candidate.roc_auc_mean>policy["target_auc"]),
        "ap_goal":bool(candidate.average_precision_mean>policy["target_ap"]),
        "gap_goal":bool(candidate.gap_roc_auc_mean<policy["target_gap"]),
        "beats_previous_auc":bool(candidate.roc_auc_mean>strongest["auc"]),
        "retains_previous_ap":bool(candidate.average_precision_mean>=strongest["ap"]),
        "retains_previous_brier":bool(candidate.brier_score_mean<=strongest["brier"]),
        "reduces_previous_gap":bool(candidate.gap_roc_auc_mean<strongest["gap"]),
        "historical_auc_improved":bool(historical["candidate_auc"]>historical["reference_auc"]),
        "historical_ap_retained":bool(historical["candidate_ap"]>=historical["reference_ap"]),
        "historical_brier_retained":bool(historical["candidate_brier"]<=historical["reference_brier"])}
    comparative=[v for k,v in flags.items() if not k.endswith("_goal")]
    return {"reference_best_fold_means":strongest,"checks":flags,
        "recommendation":"review_refined_candidate" if all(comparative) else "retain_previous_reference_pending_review",
        "independent_external_holdout":False,"promotion_authorized":False}


def compare_refinement(context,reference,manifest,data,candidates,policy,historical_count):
    run=verify_seal(reference)
    originals=pd.read_csv(run/"tables/competition_ranking.csv")
    originals=originals.loc[originals.algorithm.isin(FAMILIES)]
    original_oof={a:pd.read_csv(oof_path(run,a)) for a in REFERENCES}
    for table in original_oof.values():
        check_oof_identity(table,manifest,data)
    rows=[];fold_rows=[];decisions=[]
    previous_release=pd.read_csv(context.tables/"old_release_protocol_comparison_706.csv").set_index("algorithm")
    if not previous_release.index.is_unique:
        raise ValueError("Duplicate historical reference identity")
    hist=previous_release.loc["original_release_protocol_retrained"]
    for candidate in candidates.itertuples():
        name=candidate.algorithm
        table=pd.read_csv(oof_path(context.root,name))
        check_oof_identity(table,manifest,data)
        for ref,old in original_oof.items():
            for subset,mask in (("all",np.ones(len(table),bool)),("historical",np.arange(len(table))<historical_count)):
                evidence=bootstrap_paired_groups(_paired(old,mask),_paired(table,mask),
                    iterations=policy["bootstrap_repetitions"])
                for metric,values in evidence["metrics"].items():
                    rows.append({"algorithm":name,"reference":ref,"subset":subset,"metric":metric,
                        "reference_value":values["reference"],"candidate_value":values["candidate"],
                        "delta":values["candidate_minus_reference"],"ci95_low":values["ci95"][0],
                        "ci95_high":values["ci95"][1],"ci_includes_zero":values["ci_includes_zero"],
                        "rows":evidence["paired_samples"],"groups":evidence["clusters"]})
            for fold in sorted(table.outer_fold.unique()):
                mask=table.outer_fold.eq(fold)
                a=classification_metrics(old.y_true[mask],old.prospectivity_score[mask])
                b=classification_metrics(table.y_true[mask],table.prospectivity_score[mask])
                fold_rows.append({"algorithm":name,"reference":ref,"fold":int(fold),
                    **{key+"_delta":b[key]-a[key] for key in ("roc_auc","average_precision","brier_score")}})
        current=previous_release.loc[name]
        history={"reference_auc":float(hist.roc_auc),"candidate_auc":float(current.roc_auc),
            "reference_ap":float(hist.average_precision),"candidate_ap":float(current.average_precision),
            "reference_brier":float(hist.brier),"candidate_brier":float(current.brier)}
        entry=decision(candidate,originals,history,policy)
        decisions.append({"algorithm":name,**entry,"historical_fixed_endpoint":history})
    write_table(context.tables/"refinement_paired_comparison.csv",pd.DataFrame(rows))
    write_table(context.tables/"refinement_fold_deltas.csv",pd.DataFrame(fold_rows))
    write_table(context.tables/"refinement_decisions.csv",pd.DataFrame([
        {"algorithm":d["algorithm"],"recommendation":d["recommendation"],**d["checks"],
            **d["historical_fixed_endpoint"]} for d in decisions]))
    result={"reference_run":reference["run_id"],"scope":"development_only_reused_outer_folds",
        "historical_comparison_scope":"same_706_fixed_release_endpoint",
        "paired_current_scope":"same_fold_specific_endpoints","decisions":decisions,
        "winner":str(candidates.iloc[0].algorithm),"promotion_authorized":False}
    write_json(context.manifests/"refinement_comparison.json",result)
    return result
