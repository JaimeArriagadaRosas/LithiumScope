"""Select blend and calibration from archived grouped development OOF only."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from lithiumscope.core.scientific.classification_metrics import classification_metrics,validate_binary_inputs
from lithiumscope.model_2.methodology.evaluation.decision import freeze_inner_oof_threshold
from lithiumscope.model_2.fine_tuning.calibration import select_mode
from .geography import COORDINATES


def blend(spectral,geographic,weight):
    a,b=np.asarray(spectral,float),np.asarray(geographic,float)
    if a.shape!=b.shape or a.ndim!=1 or not np.isfinite(weight) or not 0<=weight<=1:
        raise ValueError("Invalid spectral-geographic blend")
    for values in (a,b):
        if not np.isfinite(values).all() or ((values<0)|(values>1)).any():
            raise ValueError("Invalid component scores")
    return (1-weight)*a+weight*b


def sigmoid(scores,y):
    # Regularized monotone calibration; reject a reversed or flat fit.
    model=LogisticRegression(C=10.,solver="lbfgs").fit(np.asarray(scores).reshape(-1,1),y)
    return model if float(model.coef_[0,0])>0 else None


def apply_calibration(scores,model):
    return np.asarray(scores,float) if model is None else model.predict_proba(np.asarray(scores).reshape(-1,1))[:,1]


def freeze(table,scores,train,reserved):
    return freeze_inner_oof_threshold(table[["row_index","group","inner_fold","y_true"]].assign(score=scores),
        permitted_outer_train_indices=train,reserved_outer_test_indices=reserved,objective="balanced_accuracy")


@dataclass
class FusionPolicy:
    weight: float
    calibrator: object
    threshold: float
    evidence: dict
    inner_scores: np.ndarray

    def score(self,spectral,geo):
        return apply_calibration(blend(spectral,geo,self.weight),self.calibrator)


def learn_fusion(inner,train,reserved,policy,calibration_policy):
    # These level-two cross-fits reuse level-one OOF; not an independent estimate.
    # The enclosing outer TEST is absent throughout all selection.
    table=inner.sort_values("row_index").reset_index(drop=True)
    y,sp=validate_binary_inputs(table.y_true,table.score)
    geo=table.geographic_score.to_numpy(float)
    freeze(table,sp,train,reserved)
    weights=policy["geographic_weights"]
    records=[]
    for weight in weights:
        raw=blend(sp,geo,weight)
        folds=[classification_metrics(y[ix],raw[ix]) for ix in
            [table.inner_fold.eq(f).to_numpy() for f in sorted(table.inner_fold.unique())]]
        auc=np.asarray([m["roc_auc"] for m in folds])
        ap=np.mean([m["average_precision"]-m["prevalence"] for m in folds])
        brier=np.mean([m["brier_score"] for m in folds])
        value=float(auc.mean()+.10*ap-.10*brier-.10*auc.std())
        records.append({"weight":float(weight),"auc_mean":float(auc.mean()),"ap_lift_mean":float(ap),
            "brier_mean":float(brier),"auc_std":float(auc.std()),"objective":value})
    selected=max(records,key=lambda row:(row["objective"],-row["weight"]))
    weight=selected["weight"]
    raw=blend(sp,geo,weight)
    crossfit=np.full(len(y),np.nan)
    monotone=True
    for fold in sorted(table.inner_fold.unique()):
        valid=table.inner_fold.eq(fold).to_numpy()
        model=sigmoid(raw[~valid],y[~valid])
        monotone=monotone and model is not None
        crossfit[valid]=apply_calibration(raw[valid],model)
    raw_cut=freeze(table,raw,train,reserved)
    cal_cut=freeze(table,crossfit,train,reserved)
    raw_metrics=classification_metrics(y,raw,threshold=raw_cut.selection.threshold)
    cal_metrics=classification_metrics(y,crossfit,threshold=cal_cut.selection.threshold)
    final_model=sigmoid(raw,y)
    use=bool(monotone and final_model is not None and select_mode(raw_metrics,cal_metrics,calibration_policy)=="spatial_sigmoid")
    evidence={"weight":weight,"weight_trials":records,"calibration":"sigmoid" if use else "identity",
        "raw_inner_metrics":raw_metrics,"calibrated_inner_metrics":cal_metrics,
        "calibration_crossfit_scope":"level_two_on_reused_level_one_group_oof",
        "outer_test_used_for_selection":False,"inner_rows":len(y)}
    return FusionPolicy(weight,final_model if use else None,
        float((cal_cut if use else raw_cut).selection.threshold),evidence,crossfit if use else raw)


class SpectralGeographicEstimator:
    """Requires real coordinates; no silent spectral-only fallback."""
    def __init__(self,spectral,geographic,features,policy):
        self.spectral=spectral
        self.geographic=geographic
        self.features=list(features)
        self.weight=float(policy.weight)
        self.calibrator=policy.calibrator
        self.classes_=np.array([0,1])
        if not np.array_equal(spectral.classes_,self.classes_):
            raise ValueError("Spectral classifier class order differs")

    def predict_components(self,x):
        if list(x.columns)!=self.features+list(COORDINATES):
            raise ValueError("Hybrid prediction requires ordered spectral descriptors and coordinates")
        sp=self.spectral.predict_proba(x[self.features])[:,1]
        geo,distance=self.geographic.score(x[list(COORDINATES)])
        score=apply_calibration(blend(sp,geo,self.weight),self.calibrator)
        return score,sp,geo,distance

    def predict_proba(self,x):
        score,*_=self.predict_components(x)
        return np.column_stack([1-score,score])

    def predict(self,x):
        return (self.predict_proba(x)[:,1]>=.5).astype(int)
