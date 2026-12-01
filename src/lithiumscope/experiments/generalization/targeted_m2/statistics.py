"""Measure treatment utility on original eligible TRAIN rows, without classifier fits."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata

from lithiumscope.model_2.preparation.targeted.feature_arms import apply_transform
from lithiumscope.model_2.preparation.targeted.treatments import ALIASES,NDRE


def _ratio(values):
    values=np.asarray(values,float)
    return float(values.min()/values.max()) if values.max()>0 else 0.


def _share(weights,keys):
    return float(pd.Series(weights).groupby(np.asarray(keys)).sum().max()/weights.sum())


def _signal(x,y):
    """Univariate rank separation, direction-free; descriptive, not model AUC."""
    if set(y)!={0,1}:
        raise ValueError("Binary TRAIN support required")
    ranks=rankdata(x,axis=0)
    n=int(y.sum())
    m=len(y)-n
    auc=(ranks[y==1].sum(axis=0)-n*(n+1)/2)/(n*m)
    return float(np.mean(np.abs(auc-.5)))


def population_metrics(cohort,part,arm,data,policy):
    a,b=data["parent_a"],data["parent_b"]
    y,w=data["y"],data["weights"]
    generated=data["generated"].astype(bool)
    original=~generated
    x=data["x"]
    labels=cohort.labels(part.fit,part.threshold)
    plan=cohort.plans.loc[(cohort.plans.outer_fold==part.fold)&(cohort.plans.inner_fold==part.inner)]
    sites=plan.site.to_numpy(str)
    groups=cohort.groups[part.fit]
    if not np.array_equal(plan.position.to_numpy(int),part.fit):
        raise ValueError("Misaligned population plan")
    if len(a)!=len(y) or len(b)!=len(y) or len(w)!=len(y) or len(generated)!=len(y):
        raise ValueError("Population arrays misaligned")
    if not np.isfinite(w).all() or (w<=0).any() or not np.array_equal(cohort.groups[a],cohort.groups[b]):
        raise ValueError("Invalid weights or cross-group parents")
    lookup=dict(zip(part.fit,sites,strict=True))
    if not np.array_equal(data["sites"],np.asarray([lookup[i] for i in a])):
        raise ValueError("Population site identity differs")
    if not np.array_equal(data["groups"],cohort.groups[a]):
        raise ValueError("Population group identity differs")
    expected_labels=cohort.labels(a,part.threshold)
    if arm=="site_median":
        med=dict(zip(plan.position, np.where(plan.aggregation_safe,plan.site_median_label,plan.original_label),strict=True))
        expected_labels=np.asarray([med[i] for i in a])
    if not np.array_equal(y,expected_labels) or not np.array_equal(y,cohort.labels(b,part.threshold)) and arm!="site_median":
        raise ValueError("Population labels differ from parent contract")
    alpha=data["alpha"]
    if not np.isfinite(alpha).all() or (alpha<0).any() or (alpha>1).any():
        raise ValueError("Invalid interpolation coefficients")
    aa,bb=cohort.x.iloc[a].to_numpy(float),cohort.x.iloc[b].to_numpy(float)
    if not np.allclose(x,aa+alpha[:,None]*(bb-aa),rtol=1e-9,atol=1e-9):
        raise ValueError("Population matrix differs from parent reconstruction")
    if (a[original]!=b[original]).any() or (alpha[original]!=0).any():
        raise ValueError("Original observations modified")
    if len(set(a[original]))!=original.sum():
        raise ValueError("Repeated original position")
    if arm not in ("oversample","smote_group") and generated.any():
        raise ValueError("Unexpected generated rows")
    if generated.sum()>int(np.floor(len(labels)*float(policy.get("max_synthetic_fraction",.25)))):
        raise ValueError("Augmentation budget exceeded")
    if generated.any():
        minority=int(np.argmin(np.bincount(labels,minlength=2)))
        if not np.all(y[generated]==minority):
            raise ValueError("Generated nonminority observations")
        if arm=="oversample" and ((a[generated]!=b[generated]).any() or (alpha[generated]!=0).any()):
            raise ValueError("Oversampling changed descriptors")
        if arm=="smote_group" and (any(lookup[i]==lookup[j] for i,j in zip(a[generated],b[generated])) or
                                      (alpha[generated]<=0).any() or (alpha[generated]>=1).any()):
            raise ValueError("SMOTE parents must be distinct sites")
        uses=pd.Series(np.r_[a[generated],b[generated]] if arm=="smote_group" else a[generated]).value_counts()
        if uses.max()>int(policy.get("max_parent_uses",4)):
            raise ValueError("Parent reuse limit exceeded")
    retained=np.unique(a[original])
    original_groups=cohort.groups[retained]
    original_sites={lookup[i] for i in retained}
    mass=np.bincount(y,weights=w,minlength=2)
    before=np.bincount(labels,minlength=2)
    return {"input_rows":len(labels),"output_rows":len(y),"real_rows_retained":len(retained),
        "generated_rows":int(generated.sum()),"real_retention":len(retained)/len(labels),
        "site_retention":len(original_sites)/len(set(sites)),
        "group_retention":len(set(original_groups))/len(set(groups)),
        "minority_ratio_before":_ratio(before),"minority_ratio_after":_ratio(np.bincount(y,minlength=2)),
        "weighted_class_ratio":_ratio(mass),"positive_weight_share":float(mass[1]/mass.sum()),
        "group_share_before":_share(np.ones(len(labels)),groups),
        "group_share_after":_share(w,data["groups"]),
        "site_share_before":_share(np.ones(len(labels)),sites),
        "site_share_after":_share(w,data["sites"]),
        "effective_sample_size":float(w.sum()**2/(w@w)),
        "label_changes":int((y[original]!=cohort.labels(a[original],part.threshold)).sum()),
        "output_features":x.shape[1]}


def feature_metrics(cohort,part,arm,data):
    real=cohort.x.iloc[part.fit]
    y=cohort.labels(part.fit,part.threshold)
    if not np.array_equal(data["y"],y):
        raise ValueError("Feature label identity differs")
    z=apply_transform(data,real)
    if not np.allclose(z,data["x"],rtol=1e-9,atol=1e-9):
        raise ValueError("Stored transform does not reproduce TRAIN")
    raw=real.to_numpy(float)
    cols=data["columns"]
    if len(set(cols))!=len(cols) or np.any(cols<0) or np.any(cols>=raw.shape[1]):
        raise ValueError("Invalid feature selection")
    projection=data["projection"]
    var=np.var(raw,axis=0)
    # Standardized variance retained; for PCA use variance of component scores.
    active=int((var>0).sum())
    if len(projection):
        if not np.allclose(projection@projection.T,np.eye(len(projection)),atol=1e-7):
            raise ValueError("PCA projection is not orthonormal")
        retained=float(np.var(z,axis=0).sum()/max(active,1))
    else:
        retained=float((var[cols]>0).sum()/max(active,1))
    names=list(real.columns)
    expected=[names[i] for i in cols]
    if arm=="v4_deduplicated":
        if set(names)-set(expected)!=set(ALIASES):
            raise ValueError("Unexpected exact-alias selection")
        for alias in ALIASES:
            if not np.allclose(real[alias],real[alias.replace("nir_swir22_nd_","nbr_")],atol=1e-12,rtol=1e-12):
                raise ValueError("Removed descriptors are not exact aliases")
    if arm=="v3_126" and list(cols)!=list(range(126)):
        raise ValueError("Unexpected V3 schema")
    low,high=data["lower"],data["upper"]
    if np.isnan(low).any() or np.isnan(high).any() or (low>high).any():
        raise ValueError("Invalid clipping bounds")
    clipped=(raw<low)|(raw>high)
    ndre=np.asarray([n.startswith(NDRE) for n in names])
    if clipped[:,~ndre].any() or (arm!="ndre_robust" and clipped.any()):
        raise ValueError("Unexpected descriptor clipping")
    return {"input_rows":len(y),"output_rows":len(z),"input_features":raw.shape[1],
        "output_features":z.shape[1],"standardized_variance_retained":retained,
        "rank_signal_before":_signal(raw,y),"rank_signal_after":_signal(z,y),
        "clipped_cells":int(clipped.sum()),"clipped_rows":int(clipped.any(axis=1).sum()),
        "selected_names":"|".join(expected)}
