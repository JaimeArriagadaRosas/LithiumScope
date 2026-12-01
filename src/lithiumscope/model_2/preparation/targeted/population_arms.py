"""Materialize bounded population alternatives using only eligible fitting rows.

Synthetic rows are descriptor-space interpolations, not satellite images or measured Li.
Each alternative records original parent positions, never synthetic coordinates.
"""
from collections import Counter

import numpy as np
import pandas as pd

ARMS=("reference","class_weighted","site_weighted","group_weighted","site_group_weighted",
      "site_median","group_capped","undersample","oversample","smote_group")


def _normalized(values):
    values=np.asarray(values,float)
    return values/values.mean()


def _spread(indices,groups,sites,rng,limit):
    buckets={}
    for i in rng.permutation(indices):
        buckets.setdefault(str(groups[i]),{}).setdefault(str(sites[i]),[]).append(int(i))
    selected=[]
    while len(selected)<limit:
        moved=False
        for group in sorted(buckets):
            choices=buckets[group]
            for site in list(choices):
                if choices[site]:
                    selected.append(choices[site].pop())
                    moved=True
                    break
            if len(selected)>=limit:
                break
        if not moved:
            break
        # Rotate site queues so repeated assays do not crowd out independent locations.
        for group in buckets:
            items=list(buckets[group].items())
            buckets[group]=dict(items[1:]+items[:1])
    return np.asarray(selected,int)


def _synthetic(x,y,groups,sites,minor,needed,rng,max_uses):
    from sklearn.preprocessing import StandardScaler
    values=StandardScaler().fit_transform(x)
    pairs=set()
    for i in minor:
        candidates=minor[(groups[minor]==groups[i]) & (sites[minor]!=sites[i])]
        if len(candidates):
            distances=np.sum((values[candidates]-values[i])**2,axis=1)
            order=np.argsort(distances)
            pairs.update(tuple(sorted((int(i),int(candidates[j])))) for j in order[:5] if distances[j]>0)
    parents,uses,group_uses=Counter(),Counter(),Counter()
    out=[]
    for _ in range(needed):
        available=[(i,j) for i,j in sorted(pairs) if parents[i]<max_uses and parents[j]<max_uses and uses[i,j]<2]
        if not available:
            break
        low=min(group_uses[groups[i]] for i,j in available)
        available=[(i,j) for i,j in available if group_uses[groups[i]]==low]
        i,j=available[int(rng.integers(len(available)))]
        alpha=float(rng.uniform(.1,.9))
        parents[i]+=1
        parents[j]+=1
        uses[i,j]+=1
        group_uses[groups[i]]+=1
        out.append((i,j,alpha))
    return out


def materialize(frame,plan,arm,policy,seed):
    if arm not in ARMS:
        raise ValueError("Unknown M2 population treatment")
    positions=plan.position.to_numpy(int)
    if len(positions)!=len(set(positions)):
        raise ValueError("Repeated original TRAIN positions")
    x=frame.iloc[positions,2:].to_numpy(float)
    y=plan.original_label.to_numpy(int)
    groups=frame.spatial_group.iloc[positions].astype(str).to_numpy()
    sites=plan.site.astype(str).to_numpy()
    if set(y)!={0,1} or not np.isfinite(x).all():
        raise ValueError("TRAIN must contain finite features and both classes")
    rng=np.random.default_rng(seed)
    counts=np.bincount(y,minlength=2)
    minority=int(np.argmin(counts))
    minor=np.flatnonzero(y==minority)
    major=np.flatnonzero(y!=minority)
    ratio=float(policy.get("minority_ratio",.75))
    max_uses=int(policy.get("max_parent_uses",4))
    fraction=float(policy.get("max_synthetic_fraction",.25))
    if not 0<ratio<=1 or not 0<=fraction<=1 or max_uses<1:
        raise ValueError("Invalid preventive resampling limits")
    needed=min(max(0,int(np.ceil(ratio*len(major)))-len(minor)),
               int(np.floor(len(y)*fraction)))
    a=np.arange(len(y))
    b=a.copy()
    alpha=np.zeros(len(y))
    weights=np.ones(len(y))
    labels=y.copy()
    site_weight=plan.site_weight.to_numpy(float)
    group_sizes=pd.Series(groups).map(pd.Series(groups).value_counts()).to_numpy(float)
    if arm=="class_weighted":
        weights=_normalized(1/counts[y])
    elif arm=="site_weighted":
        weights=_normalized(site_weight)
    elif arm=="group_weighted":
        weights=_normalized(1/np.sqrt(group_sizes))
    elif arm=="site_group_weighted":
        site_mass=pd.Series(site_weight).groupby(groups).transform("sum").to_numpy(float)
        weights=_normalized(site_weight/np.sqrt(site_mass))
    elif arm=="site_median":
        safe=plan.aggregation_safe.to_numpy(bool)
        a=np.flatnonzero(~safe | plan.aggregate_selected.to_numpy(bool))
        b=a.copy()
        alpha=np.zeros(len(a))
        labels=np.where(safe,plan.site_median_label.to_numpy(int),y)[a]
        weights=np.ones(len(a))
    elif arm=="group_capped":
        cap=max(2,int(np.ceil(np.quantile(pd.Series(groups).value_counts(),.75))))
        keep=[]
        for group in sorted(set(groups)):
            part=np.flatnonzero(groups==group)
            if len(part)<=cap:
                keep.extend(part)
                continue
            # Keep both classes when present, then favor distinct sites within each group.
            initial=[_spread(part[y[part]==c],groups,sites,rng,1)[0] for c in (0,1) if (y[part]==c).any()]
            remaining=np.setdiff1d(part,initial)
            keep.extend(initial+_spread(remaining,groups,sites,rng,max(0,cap-len(initial))).tolist())
        a=np.asarray(sorted(keep),int)
        b=a.copy()
        alpha=np.zeros(len(a))
        labels=y[a]
        weights=np.ones(len(a))
    elif arm=="undersample":
        keep=_spread(major,groups,sites,rng,min(len(major),int(np.floor(len(minor)/ratio))))
        a=np.sort(np.r_[minor,keep])
        b=a.copy()
        alpha=np.zeros(len(a))
        labels=y[a]
        weights=np.ones(len(a))
    elif arm in ("oversample","smote_group") and needed:
        if arm=="oversample":
            repeated=np.repeat(minor,max_uses)
            # Distinct groups get priority; cap each original parent.
            added=_spread(repeated,groups,sites,rng,min(needed,len(repeated)))
            pairs=[(int(i),int(i),0.) for i in added]
        else:
            pairs=_synthetic(x,y,groups,sites,minor,needed,rng,max_uses)
            if not pairs:
                raise ValueError("SMOTE no factible: faltan padres minoritarios distintos del mismo grupo")
        if pairs:
            a=np.r_[a,[i for i,j,t in pairs]]
            b=np.r_[b,[j for i,j,t in pairs]]
            alpha=np.r_[alpha,[t for i,j,t in pairs]]
            labels=np.r_[labels,np.full(len(pairs),minority,int)]
            weights=np.ones(len(a))
    if set(labels)!={0,1}:
        raise ValueError("Treatment would remove a class")
    values=x[a]+alpha[:,None]*(x[b]-x[a])
    if not np.isfinite(values).all() or not np.isfinite(weights).all() or (weights<=0).any():
        raise ValueError("Invalid materialized treatment")
    if not np.array_equal(groups[a],groups[b]):
        raise ValueError("Synthetic parent crosses spatial groups")
    return {"x":values,"y":labels,"weights":weights,"parent_a":positions[a],"parent_b":positions[b],
        "alpha":alpha,"groups":groups[a].astype(str),"sites":sites[a].astype(str),
        "original_positions":positions,"generated":np.arange(len(a))>=len(y) if arm in ("oversample","smote_group") else np.zeros(len(a),bool)}
