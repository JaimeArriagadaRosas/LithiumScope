"""Compare raw and sigmoid calibration using the same grouped internal OOF cases."""
from lithiumscope.core.scientific.evaluation.classification_metrics import classification_metrics
from lithiumscope.model_2.training.calibration.operating import learn_operating_policy,fit_policy


def select_mode(raw,sigmoid,policy):
    if (raw["brier_score"]-sigmoid["brier_score"]>=policy["calibration_min_brier_gain"]
        and sigmoid["roc_auc"]>=raw["roc_auc"]-policy["calibration_max_auc_loss"]
        and sigmoid["average_precision"]>=raw["average_precision"]-policy["calibration_max_ap_loss"]
        and sigmoid["balanced_accuracy"]>=raw["balanced_accuracy"]-policy["calibration_max_ba_loss"]):
        return "spatial_sigmoid"
    return "legacy"


def choose_calibration(algorithm,device,seed,params,x,y,groups,*,row_indices,reserved_indices,
                       inner_folds,objective,row_context,policy):
    alternatives={}
    for mode in ("legacy","spatial_sigmoid"):
        def fit(a,b,c):
            return fit_policy(algorithm,device,seed,params,a,b,c,inner_folds,mode,row_context=row_context)
        frozen,table=learn_operating_policy(x,y,groups,fit=fit,row_indices=row_indices,
            reserved_indices=reserved_indices,n_splits=inner_folds,objective=objective)
        metrics=classification_metrics(table.y_true,table.score,threshold=frozen.selection.threshold)
        alternatives[mode]=(frozen,table,metrics)
    left,right=(alternatives[m][1] for m in ("legacy","spatial_sigmoid"))
    if not left[["row_index","inner_fold","y_true"]].equals(right[["row_index","inner_fold","y_true"]]):
        raise ValueError("Calibration comparison is not paired")
    mode=select_mode(alternatives["legacy"][2],alternatives["spatial_sigmoid"][2],policy)
    evidence={"calibration_selected":mode}
    for name,(_,_,metrics) in alternatives.items():
        for key in ("brier_score","roc_auc","average_precision","balanced_accuracy","recall"):
            evidence[f"calibration_{name}_{key}"]=metrics[key]
    frozen,table,_=alternatives[mode]
    return mode,frozen,table,evidence
