"""Compare predictive and operating utility with explicit, nonpromotion guardrails."""
import numpy as np
import pandas as pd
from lithiumscope.model_2.diagnostics.paired_uncertainty import bootstrap_paired_groups
from lithiumscope.results.atomic_exports import write_json,write_table

HISTORICAL="original_release_protocol_retrained"


def choose_candidate(ranking,historical,policy):
    refs=ranking.loc[ranking.algorithm.str.startswith(("original_","refined_"))]
    originals=ranking.loc[ranking.algorithm.str.startswith("original_")]
    hist=historical.set_index("algorithm")
    old=hist.loc[HISTORICAL]
    best={k:float(refs[k].min() if k=="brier_score_mean" else refs[k].max())
        for k in ("roc_auc_mean","average_precision_mean","brier_score_mean","operating_balanced_accuracy_mean")}
    old_oper=float(originals.operating_balanced_accuracy_mean.max())
    decisions=[]
    for row in ranking.itertuples():
        if not row.algorithm.startswith(("refined_","hybrid_")):
            continue
        h=hist.loc[row.algorithm]
        historical_checks={"historical_auc":bool(h.roc_auc>=old.roc_auc),
            "historical_ap":bool(h.average_precision>=old.average_precision-policy["historical_ap_tolerance"]),
            "historical_brier":bool(h.brier<=old.brier+policy["brier_tolerance"])}
        discrimination=(row.roc_auc_mean>=best["roc_auc_mean"]+policy["min_auc_gain"]
            and row.average_precision_mean>=best["average_precision_mean"]+policy["min_ap_gain"]
            and row.operating_balanced_accuracy_mean>=best["operating_balanced_accuracy_mean"]-policy["operating_ba_tolerance"])
        operating=(row.operating_balanced_accuracy_mean>=old_oper+policy["min_operating_gain"]
            and row.roc_auc_mean>=best["roc_auc_mean"]-policy["auc_tolerance"]
            and row.average_precision_mean>=best["average_precision_mean"]-policy["ap_tolerance"])
        brier_ok=bool(row.brier_score_mean<=best["brier_score_mean"]+policy["brier_tolerance"])
        eligible=bool((discrimination or operating) and brier_ok and all(historical_checks.values()))
        integral=bool(row.roc_auc_mean>best["roc_auc_mean"] and row.average_precision_mean>best["average_precision_mean"]
            and row.operating_balanced_accuracy_mean>=best["operating_balanced_accuracy_mean"]
            and row.brier_score_mean<=best["brier_score_mean"]
            and h.roc_auc>old.roc_auc and h.average_precision>=old.average_precision and h.brier<=old.brier)
        decisions.append({"algorithm":row.algorithm,"discrimination_route":bool(discrimination),
            "operating_route":bool(operating),"brier_guard":brier_ok,**historical_checks,
            "review_eligible":eligible,"integral_point_estimate_improvement":integral,
            "historical_auc_value":float(h.roc_auc),"historical_ap_value":float(h.average_precision),
            "historical_brier_value":float(h.brier),
            "utility":float(row.roc_auc_mean+.15*row.average_precision_mean+.25*row.operating_balanced_accuracy_mean-.10*row.brier_score_mean)})
    eligible=[d for d in decisions if d["review_eligible"]]
    winner=max(eligible,key=lambda d:(d["integral_point_estimate_improvement"],d["utility"],d["algorithm"]))["algorithm"] if eligible else None
    return {"candidate":winner,"decision":"candidate_for_review" if winner else "retain_previous_and_revisit_data",
        "reference_best":best,"original_best_operating_ba":old_oper,"checks":decisions,
        "independent_external_holdout":False,"promotion_authorized":False,
        "scope":"reused_development_folds_not_confirmatory"}


def paired_reports(context,ranking,policy,repetitions):
    historical=pd.read_csv(context.tables/"old_release_protocol_comparison_706.csv")
    report=choose_candidate(ranking,historical,policy)
    write_table(context.tables/"final_evaluation_decisions.csv",pd.DataFrame(report["checks"]))
    write_json(context.manifests/"final_evaluation_decision.json",report)
    refs=["original_random_forest","original_extra_trees","refined_random_forest","refined_extra_trees","geographic_baseline"]
    def table(name):
        return pd.read_csv(context.tables/f"oof_predictions_{name}.csv").rename(columns={"row_position":"sample_index","prospectivity_score":"score"})
    old={a:table(a) for a in refs}
    rows=[]
    for name in ranking.algorithm:
        if not name.startswith(("refined_","hybrid_")):
            continue
        candidate=table(name)
        for ref,data in old.items():
            if name==ref:
                continue
            if not np.array_equal(data.sample_index,candidate.sample_index) or not np.array_equal(data.spatial_group,candidate.spatial_group):
                raise ValueError("Unpaired candidate rows")
            evidence=bootstrap_paired_groups(data,candidate,iterations=repetitions)
            for metric,m in evidence["metrics"].items():
                rows.append({"algorithm":name,"reference":ref,"metric":metric,
                    "reference_value":m["reference"],"candidate_value":m["candidate"],
                    "delta":m["candidate_minus_reference"],"ci95_low":m["ci95"][0],"ci95_high":m["ci95"][1],
                    "ci_includes_zero":m["ci_includes_zero"],"rows":evidence["paired_samples"],"groups":evidence["clusters"]})
    write_table(context.tables/"final_evaluation_paired.csv",pd.DataFrame(rows))
    return report
