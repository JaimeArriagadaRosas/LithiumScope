"""Fit data transforms only in TRAIN; persist numeric parameters for later validation/inference."""
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.feature_selection import mutual_info_classif
from sklearn.preprocessing import StandardScaler

from lithiumscope.core.scientific.data.feature_selection import correlation_columns
from .treatments import ALIASES,NDRE

FEATURE_ARMS=("v4","v4_deduplicated","v3_126","correlation_filter","kbest48","pca48","ndre_robust")


def transform_data(x,labels,arm,seed):
    if arm not in FEATURE_ARMS:
        raise ValueError("Unknown spectral representation")
    names=list(x.columns)
    values=x.to_numpy(float)
    selected=np.arange(len(names))
    lower=np.full(len(names),-np.inf)
    upper=np.full(len(names),np.inf)
    if arm=="v4_deduplicated":
        if not set(ALIASES)<=set(names):
            raise ValueError("Missing redundant aliases")
        selected=np.asarray([i for i,n in enumerate(names) if n not in ALIASES])
    elif arm=="v3_126":
        selected=selected[:126]
    elif arm=="correlation_filter":
        keep=set(correlation_columns(x,threshold=.98))
        selected=np.asarray([i for i,n in enumerate(names) if n in keep])
    elif arm=="ndre_robust":
        for i,n in enumerate(names):
            if n.startswith(NDRE):
                lower[i],upper[i]=np.quantile(values[:,i],[.01,.99])
    clipped=np.clip(values,lower,upper)
    # Drop constant columns in learned representations only. Keep exact 170/164/126 contracts.
    if arm in ("correlation_filter","kbest48","pca48"):
        selected=selected[np.std(clipped[:,selected],axis=0)>0]
    if not len(selected):
        raise ValueError("No usable TRAIN features")
    scaler=StandardScaler().fit(clipped[:,selected])
    z=scaler.transform(clipped[:,selected])
    projection=np.empty((0,len(selected)))
    center=np.zeros(len(selected))
    if arm=="kbest48":
        k=min(48,len(selected),len(x)-1)
        mi=mutual_info_classif(z,labels,random_state=seed,n_neighbors=min(3,len(x)-1))
        keep=np.sort(np.argsort(-mi,kind="stable")[:k])
        selected=selected[keep]
        scaler=StandardScaler().fit(clipped[:,selected])
        z=scaler.transform(clipped[:,selected])
        projection=np.empty((0,len(selected)))
        center=np.zeros(len(selected))
    elif arm=="pca48":
        k=min(48,len(selected),len(x)-1)
        pca=PCA(n_components=k,svd_solver="full").fit(z)
        projection=pca.components_
        center=pca.mean_
        z=pca.transform(z)
    if not np.isfinite(z).all():
        raise ValueError("Nonfinite transformed TRAIN")
    return {"x":z,"input_names":np.asarray(names,str),"columns":selected,"lower":lower,"upper":upper,
        "mean":scaler.mean_,"scale":scaler.scale_,"projection":projection,"center":center,
        "output_names":np.asarray([f"PC{i+1}" for i in range(z.shape[1])] if arm=="pca48" else [names[i] for i in selected],str)}


def apply_transform(record,x):
    if list(x.columns)!=record["input_names"].tolist():
        raise ValueError("Spectral transform input schema changed")
    values=np.clip(x.to_numpy(float),record["lower"],record["upper"])
    z=(values[:,record["columns"]]-record["mean"])/record["scale"]
    if len(record["projection"]):
        z=(z-record["center"])@record["projection"].T
    return z
