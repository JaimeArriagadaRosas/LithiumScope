"""Stratified OOF and TRAIN/TEST gaps from completed predictions; zero new fits."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score,average_precision_score
from lithiumscope.results.atomic_exports import write_table


def _stratum(y,scores,cuts):
    predicted=scores>=cuts
    pos=y==1
    neg=~pos
    return {"rows":len(y),"positive_support":int(pos.sum()),"negative_support":int(neg.sum()),
        "prevalence":float(pos.mean()),"mean_score":float(scores.mean()),
        "roc_auc":float(roc_auc_score(y,scores)) if pos.any() and neg.any() else None,
        "average_precision":float(average_precision_score(y,scores)) if pos.any() and neg.any() else None,
        "brier":float(np.mean((scores-y)**2)),
        "recall_operating":float(predicted[pos].mean()) if pos.any() else None,
        "specificity_operating":float((~predicted[neg]).mean()) if neg.any() else None}


def export_prepared_diagnostics(context,data,results,lithium_column):
    if not results:
        return
    nearest=pd.read_csv(context.manifests/"outer_spatial_nearest.csv").sort_values("test_position")
    if nearest.test_position.tolist()!=list(range(len(data.y))):
        raise ValueError("Spatial diagnostic OOF identity differs")
    li=data.frame[lithium_column].to_numpy(float)
    strata={"spatial_group":data.groups.astype(str).to_numpy(),
        "lithium_ppm":np.asarray(pd.cut(li,[-np.inf,10,20,40,np.inf],right=False).astype(str)),
        "distance_km":np.asarray(pd.cut(nearest.nearest_fit_distance_m/1000,[-np.inf,1,10,50,np.inf],right=False).astype(str))}
    rows=[];gaps=[]
    y=data.y.to_numpy(int)
    for algorithm,result in results.items():
        scores=np.asarray(result.probabilities,float)
        folds=result.fold_table.set_index("fold")
        cuts=data.fold_ids.map(folds.operating_threshold).to_numpy(float)
        if not np.isfinite(cuts).all() or len(scores)!=len(y):
            raise ValueError("Operating OOF evidence differs from cohort")
        for kind,values in strata.items():
            for value in sorted(set(values)):
                mask=values==value
                rows.append({"algorithm":algorithm,"dimension":kind,"stratum":value,**_stratum(y[mask],scores[mask],cuts[mask])})
        gaps.append({"algorithm":algorithm,"train_auc":folds.train_roc_auc.mean(),"outer_auc":folds.roc_auc.mean(),
            "gap_auc":folds.gap_roc_auc.mean(),"train_ap":folds.train_average_precision.mean(),
            "outer_ap":folds.average_precision.mean(),"gap_ap":folds.gap_average_precision.mean(),
            "auc_std":folds.roc_auc.std(ddof=0),"ap_std":folds.average_precision.std(ddof=0),
            "outer_brier":folds.brier_score.mean(),"scope":"development_only"})
    write_table(context.tables/"prepared_stratified_generalization.csv",pd.DataFrame(rows))
    write_table(context.tables/"prepared_generalization_gaps.csv",pd.DataFrame(gaps))
