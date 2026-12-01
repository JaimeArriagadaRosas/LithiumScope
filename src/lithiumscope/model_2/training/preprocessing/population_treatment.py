"""Fit-local spatial weights; site/group identities never enter prediction features."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

PROFILE="targeted_refinement_v2"
POPULATIONS=("reference","site_group_weighted")
REPRESENTATIONS=("v4","v4_deduplicated")


def row_context(manifest,x,groups):
    """Encode identities only, not counts, from the verified aligned manifest."""
    if len(manifest)!=len(x) or len(groups)!=len(x) or not x.index.is_unique:
        raise ValueError("Prepared metadata is not aligned with training rows")
    if not np.array_equal(manifest.spatial_group.astype(str),np.asarray(groups).astype(str)):
        raise ValueError("Prepared spatial groups differ")
    coords=manifest[["latitude","longitude"]]
    if not np.isfinite(coords.to_numpy(float)).all():
        raise ValueError("Invalid prepared site coordinates")
    sites=coords.latitude.round(5).astype(str)+"|"+coords.longitude.round(5).astype(str)
    site_codes=pd.factorize(sites,sort=True)[0]
    group_codes=pd.factorize(manifest.spatial_group.astype(str),sort=True)[0]
    return tuple((int(i),int(s),int(g)) for i,s,g in zip(x.index,site_codes,group_codes,strict=True))


def restrict_context(context,x):
    if context is None:
        return None
    lookup={i:(s,g) for i,s,g in context}
    if len(lookup)!=len(context) or not x.index.is_unique or not set(x.index)<=set(lookup):
        raise ValueError("Missing or duplicate fitting row identity")
    return tuple((int(i),*lookup[i]) for i in x.index)


def fit_weights(x,context,population):
    if population not in POPULATIONS or context is None:
        raise ValueError("Unknown or missing prepared population contract")
    local=restrict_context(context,x)
    sites=np.asarray([s for _,s,_ in local])
    groups=np.asarray([g for _,_,g in local])
    site_mass=1/pd.Series(sites).map(pd.Series(sites).value_counts()).to_numpy(float)
    if population=="reference":
        w=np.ones(len(x))
    else:
        mass=pd.Series(site_mass).groupby(groups).transform("sum").to_numpy(float)
        w=site_mass/np.sqrt(mass)
        w=w/w.mean()
    if not np.isfinite(w).all() or (w<=0).any():
        raise ValueError("Invalid fit-local spatial weights")
    return w,{"population_treatment":population,"rows":len(x),"sites":int(len(set(sites))),
        "groups":int(len(set(groups))),"weight_min":float(w.min()),"weight_max":float(w.max()),
        "effective_sample_size":float(w.sum()**2/(w@w)),
        "dominant_group_weight_share":float(pd.Series(w).groupby(groups).sum().max()/w.sum()),
        "weight_sum":float(w.sum()),"scope":"actual_fit_rows_only"}


class SiteGroupPipeline(Pipeline):
    """Recompute weights on each fit, including sklearn calibration clones.

    No external row metadata is needed by predict/predict_proba. The row index
    is used only during fit; it must preserve the original prepared identity.
    """
    def __init__(self,steps,*,context,population,memory=None,verbose=False):
        super().__init__(steps,memory=memory,verbose=verbose)
        self.context=context
        self.population=population

    def fit(self,X,y=None,**params):
        if params:
            raise ValueError("External fit weights would duplicate the population policy")
        weights,self.population_evidence_=fit_weights(X,self.context,self.population)
        return super().fit(X,y,classifier__sample_weight=weights)


def fitted_population_evidence(estimator):
    pipelines=[estimator]
    if hasattr(estimator,"calibrated_classifiers_"):
        pipelines=[entry.estimator for entry in estimator.calibrated_classifiers_]
    records=[p.population_evidence_ for p in pipelines]
    return {"scope":"fitted_estimator_development_only","fitted_estimators":records}
