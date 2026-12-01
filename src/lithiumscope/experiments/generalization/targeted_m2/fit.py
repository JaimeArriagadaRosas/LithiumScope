"""Fixed-budget classifier probes; training/validation scores on original real rows."""
from dataclasses import dataclass,asdict
from time import monotonic

import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
from sklearn.pipeline import Pipeline

from lithiumscope.experiments.generalization.arms import M2_REGULAR
from lithiumscope.model_2.training.factory import create_model
from lithiumscope.resources.manager import estimator_thread_scope


BUDGET={"random_forest":{"n_estimators":120},"extra_trees":{"n_estimators":120},
        "xgboost":{"n_estimators":120},"catboost":{"iterations":120},
        "hist_gradient_boosting":{"max_iter":120},"svm_rbf":{}}


@dataclass(frozen=True)
class Arm:
    population: str="reference"
    representation: str="v4"
    regularized: bool=False

    @property
    def name(self):
        return self.population+"__"+self.representation+("__regularized" if self.regularized else "")

    def record(self):
        return {"arm":self.name,**asdict(self)}


def base_arms():
    from lithiumscope.model_2.preparation.targeted.population_arms import ARMS
    from lithiumscope.model_2.preparation.targeted.feature_arms import FEATURE_ARMS
    return [*[Arm(population=p) for p in ARMS],*[Arm(representation=r) for r in FEATURE_ARMS if r!="v4"],Arm(regularized=True)]


def params_for(algorithm,arm):
    params=dict(BUDGET[algorithm])
    if arm.regularized:
        params.update(M2_REGULAR[algorithm])
    # Isolate the effect of prepared weights and resampling, no hidden double weighting.
    if algorithm in ("random_forest","extra_trees","hist_gradient_boosting","svm_rbf"):
        params["class_weight"]=None
    return params


def rank_metrics(y,scores):
    if set(y)!={0,1}:
        return {"roc_auc":None,"ap":None}
    if not np.isfinite(scores).all():
        raise ValueError("Nonfinite diagnostic score")
    return {"roc_auc":float(roc_auc_score(y,scores)),"ap":float(average_precision_score(y,scores))}


def fit_arrays(algorithm,arm,device,seed,arrays,y_train,y_valid):
    fit,y,w,real,valid,pop=arrays
    if (len(fit)!=len(y) or len(y)!=len(w) or len(real)!=len(y_train) or len(valid)!=len(y_valid)
            or not np.isfinite(fit).all() or not np.isfinite(w).all() or (w<=0).any()):
        raise ValueError("Invalid materialized classifier inputs")
    estimator=create_model(algorithm,device,seed,params_for(algorithm,arm),calibrated=False)
    with estimator_thread_scope():
        kwargs={"model__sample_weight":w} if isinstance(estimator,Pipeline) else {"sample_weight":w}
        estimator.fit(fit,y,**kwargs)
    probability=hasattr(estimator,"predict_proba")
    def score(x):
        return np.asarray(estimator.predict_proba(x)[:,1] if probability else estimator.decision_function(x),float)
    train_scores,test_scores=score(real),score(valid)
    train=rank_metrics(y_train,train_scores)
    test=rank_metrics(y_valid,test_scores)
    if test["roc_auc"] is None or train["roc_auc"] is None:
        raise ValueError("Missing binary support for diagnostic metrics")
    result={**test,**{"train_"+k:v for k,v in train.items()},
            "auc_gap":train["roc_auc"]-test["roc_auc"],"real_train":len(real),
            "fit_rows":len(y),"generated":int(pop["generated"].sum()),"features":fit.shape[1],
            "test_rows":len(valid),"test_prevalence":float(np.mean(y_valid)),
            "effective_weight":float(w.sum()),"score_kind":"probability_uncalibrated" if probability else "margin"}
    return result,test_scores


def evaluate(cohort,part,algorithm,arm,device,seed):
    start=monotonic()
    arrays=cohort.arrays(part,arm.population,arm.representation)
    y_train=cohort.labels(part.fit,part.threshold)
    y_valid=cohort.labels(part.reserved,part.threshold)
    result,scores=fit_arrays(algorithm,arm,device,seed,arrays,y_train,y_valid)
    historical=part.reserved<cohort.historical_count
    for name,mask in (("historical",historical),("provisional",~historical)):
        sub=rank_metrics(y_valid[mask],scores[mask])
        result.update({name+"_rows":int(mask.sum()),**{name+"_"+k:v for k,v in sub.items()}})
    return {**result,"threshold_ppm":part.threshold,"elapsed_seconds":monotonic()-start},scores,y_valid
