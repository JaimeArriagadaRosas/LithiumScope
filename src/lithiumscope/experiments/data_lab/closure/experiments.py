"""Fixed-budget new hypotheses; all fitted transforms are TRAIN-only."""
import numpy as np
import pandas as pd

from lithiumscope.model_1.training.factory import build_pipeline
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema
from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator
from ..evaluation.runner import PARAMS as ORIGINAL_PARAMS
from ..evaluation.metrics import metrics
from ..preparation.variants import fit_variant,transform
from ..preparation.fold_preparation import matrix_digest
from lithiumscope.core.reproducibility import canonical_json_hash

COMBINED="ilr_without_categories"
PARAMS={"random_forest":dict(ORIGINAL_PARAMS["random_forest"]),
        "svm":{"kernel":"rbf","C":10.0,"epsilon":.1,"gamma":"scale"}}
BUDGET=100


def make_matrix(data,fit,held,arm):
    x,_,groups,_,eligible,numeric,categorical=data
    fit,held=np.asarray(fit,dtype=int),np.asarray(held,dtype=int)
    if (not eligible[fit].all() or np.intersect1d(fit,held).size
            or set(groups.iloc[fit])&set(groups.iloc[held])):
        raise ValueError("Invalid TRAIN partition for closure")
    xx,hh=x.iloc[fit],x.iloc[held]
    state=fit_variant(xx,numeric,categorical,"ilr_oxides" if arm==COMBINED else arm)
    if arm==COMBINED:
        state["categorical"]=[]
        # Keep the actual transform variant ILR and remove categories through its schema.
    a,b=transform(xx,state),transform(hh,state)
    if not a.index.equals(xx.index) or not b.index.equals(hh.index):
        raise ValueError("Closure changed observation identity")
    return fit,held,a,b,state


def jobs(data,plan,matrices,viable):
    result=[]
    for fold,(train,test,inner) in enumerate(plan,1):
        for i,(fit,held) in enumerate([(train,test),*inner]):
            result.append(("spatial","random_forest",COMBINED,fold,i,
                           make_matrix(data,fit,held,COMBINED)))
            for arm in ("reference","ilr_oxides"):
                result.append(("spatial","svm",arm,fold,i,matrices[(fold,i,arm)]))
        if fold in viable:
            fit,held=viable[fold]
            for arm in ("reference","ilr_oxides"):
                result.append(("publication_purge","random_forest",arm,fold,0,
                               make_matrix(data,fit,held,arm)))
    if len(result)>BUDGET:
        raise ValueError("Approved fit budget exceeded")
    return result


def execute(job,data,device):
    regime,algorithm,arm,fold,i,matrix=job
    x,y,groups,sources,_,_,_=data
    fit,held,train,reserved,state=matrix
    seed=42+10*fold+i
    schema=FeatureSchema(state["numeric"],state["categorical"],2,"stable_v1")
    model=build_pipeline(algorithm,device,seed,schema,PARAMS[algorithm],target_transform="identity")
    fit_regression_estimator(model,train,y.iloc[fit],groups.iloc[fit])
    pred=np.asarray(model.predict(reserved),float).reshape(-1)
    train_pred=np.asarray(model.predict(train),float).reshape(-1)
    context={"regime":regime,"algorithm":algorithm,"arm":arm,"outer_fold":fold,"inner_fold":i}
    result={**context,"state":"ok",**metrics(y.iloc[held],pred),
            **{"train_"+k:v for k,v in metrics(y.iloc[fit],train_pred).items()},
            "fit_sha256":matrix_digest(train),"reserved_sha256":matrix_digest(reserved),
            "contract_sha256":canonical_json_hash(state),"seed":seed}
    rows=pd.DataFrame({"row_id":x.index[held].astype(str),"group":groups.iloc[held].to_numpy(),
        "source":sources.iloc[held].to_numpy(),"actual":y.iloc[held].to_numpy(),"prediction":pred})
    return result,rows.assign(**context)
