"""Exploratory learning curves on final-inner TRAIN groups, never outer TEST."""
import numpy as np
import pandas as pd

from lithiumscope.model_2.preparation.targeted.treatments import train_site_plan
from lithiumscope.model_2.preparation.targeted.population_arms import materialize
from lithiumscope.model_2.preparation.targeted.feature_arms import transform_data,apply_transform
from .fit import fit_arrays


def learning_curves(cohort,parts,algorithm,arm,device,seed,cfg):
    rows=[]
    for part in parts[1:]:
        rng=np.random.default_rng(seed+part.inner)
        groups=rng.permutation(np.unique(cohort.groups[part.fit]))
        for fraction in (.5,.75):
            take=max(2,int(np.ceil(fraction*len(groups))))
            chosen=part.fit[np.isin(cohort.groups[part.fit],groups[:take])]
            row={"algorithm":algorithm,**arm.record(),"inner_fold":part.inner,"group_fraction":fraction,
                 "actual_groups":take,"real_train":len(chosen),"threshold_ppm":part.threshold,
                 "scope":"exploratory_fixed_inner_endpoint","state":"blocked"}
            try:
                plan=train_site_plan(cohort.manifest,cohort.frame,cohort.quality,chosen,
                    fold=0,inner=part.inner,threshold=part.threshold)
                pop=materialize(cohort.frame,plan,arm.population,cfg["training"]["targeted_preparation"],seed+part.inner)
                transform=transform_data(cohort.x.iloc[chosen],plan.original_label.to_numpy(int),
                    arm.representation,seed+part.inner)
                fit=apply_transform(transform,pd.DataFrame(pop["x"],columns=cohort.x.columns))
                arrays=(fit,pop["y"],pop["weights"],transform["x"],
                    apply_transform(transform,cohort.x.iloc[part.reserved]),pop)
                result,_=fit_arrays(algorithm,arm,device,seed+part.inner,arrays,
                    cohort.labels(chosen,part.threshold),cohort.labels(part.reserved,part.threshold))
                row.update(result,state="ok")
            except ValueError as exc:
                row["reason"]=str(exc)
            rows.append(row)
    return rows
