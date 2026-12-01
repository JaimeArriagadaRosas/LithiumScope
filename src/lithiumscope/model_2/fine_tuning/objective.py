"""Inner-only discrimination, AP lift, generalization gap and stability."""
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score


def fold_metrics(model,x_train,y_train,x_valid,y_valid):
    train=model.predict_proba(x_train)[:,1]
    valid=model.predict_proba(x_valid)[:,1]
    a=float(roc_auc_score(y_valid,valid))
    t=float(roc_auc_score(y_train,train))
    return {"auc":a,"train_auc":t,"ap":float(average_precision_score(y_valid,valid)),
        "prevalence":float(np.mean(y_valid)),"gap":t-a}


def fold_utilities(records,policy):
    if not records:
        raise ValueError("Missing inner fold evidence")
    stability=float(np.std([r["auc"] for r in records],ddof=0))
    return [float(r["auc"]+policy["ap_lift_weight"]*(r["ap"]-r["prevalence"])
        -policy["gap_penalty"]*max(0.,r["gap"])-policy["stability_penalty"]*stability) for r in records]
