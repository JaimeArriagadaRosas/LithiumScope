"""At most twelve small linear diagnostic fits, never a family competition."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score
from threadpoolctl import threadpool_limits

MAX_FITS=12
# Fixed, interpretable questions: combined spatial weighting, synthetic minority descriptors,
# and supervised reduction versus the same unchanged control.
ARMS=(("reference","v4"),("site_group_weighted","v4"),("smote_group","v4"),("reference","kbest48"))


def run_probes(cohort,metrics):
    parts=cohort.partitions[0][1:]
    if len(parts)!=3 or len(parts)*len(ARMS)>MAX_FITS:
        raise ValueError("Diagnostic fit budget exceeded or unexpected inner protocol")
    rows=[]
    for population,representation in ARMS:
        for part in parts:
            record={"arm":population+"__"+representation,"inner_fold":part.inner,"state":"blocked","fits_attempted":0}
            selected=metrics.loc[(metrics.outer_fold==0)&(metrics.inner_fold==part.inner)]
            ready=selected.loc[((selected.kind=="population")&(selected.arm==population))|
                               ((selected.kind=="features")&(selected.arm==representation))]
            if len(ready)!=2 or not ready.state.eq("ok").all():
                record["reason"]="Invalid prepared alternative"
                rows.append(record)
                continue
            try:
                fit,y,w,real,valid,pop=cohort.arrays(part,population,representation)
                # No hyperparameter search, no outer TEST, no estimator persistence.
                model=LogisticRegression(C=.1,solver="liblinear",max_iter=200,random_state=42)
                record["fits_attempted"]=1
                with threadpool_limits(limits=1):
                    model.fit(fit,y,sample_weight=w)
                    scores=model.decision_function(valid)
                    train_scores=model.decision_function(real)
                truth=cohort.labels(part.reserved,part.threshold)
                train_truth=cohort.labels(part.fit,part.threshold)
                auc=float(roc_auc_score(truth,scores))
                record.update(state="ok",auc=auc,ap=float(average_precision_score(truth,scores)),
                    train_auc=float(roc_auc_score(train_truth,train_scores)),fit_rows=len(y),features=fit.shape[1])
            except (ValueError,RuntimeError) as exc:
                record.update(state="failed",reason=str(exc))
            rows.append(record)
        cohort.cache.clear()
    return pd.DataFrame(rows)
