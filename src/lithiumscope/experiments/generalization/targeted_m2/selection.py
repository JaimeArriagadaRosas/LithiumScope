"""Bounded, nested treatment selection; no access to outer scores when choosing arms."""
from collections import defaultdict
import numpy as np

from .fit import Arm,base_arms


def rank_inner(records,expected):
    grouped=defaultdict(list)
    for row in records:
        grouped[row["arm"]].append(row)
    ranking=[]
    for name,rows in grouped.items():
        if len(rows)!=expected or any(r["state"]!="ok" for r in rows):
            continue
        arm=Arm(rows[0]["population"],rows[0]["representation"],rows[0]["regularized"])
        ranking.append((arm,float(np.mean([r["roc_auc"] for r in rows])),
                        float(np.mean([r["ap"] for r in rows])),float(np.mean([r["auc_gap"] for r in rows]))))
    return sorted(ranking,key=lambda r:(-r[1],-r[2],abs(r[3]),r[0].name))


def combinations(ranking):
    populations=[a.population for a,*_ in ranking if a.population!="reference" and a.representation=="v4" and not a.regularized][:2]
    features=[a.representation for a,*_ in ranking if a.population=="reference" and a.representation!="v4" and not a.regularized][:2]
    extra=[Arm(p,r) for p in populations for r in features]
    if populations and features:
        extra.append(Arm(populations[0],features[0],True))
    return extra


def run_inner(cohort,parts,algorithm,device,seed,fit,progress):
    records=[]
    def evaluate_arms(arms):
        for arm in arms:
            # A treatment must also be viable for the corresponding outer/final refit.
            # This checks only TRAIN materialization, never the reserved scores.
            if not all(cohort.ready(part,arm.population,arm.representation) for part in parts):
                records.append({**arm.record(),"state":"blocked_preflight","inner_fold":None})
                continue
            for part in parts[1:]:
                row={**arm.record(),"inner_fold":part.inner}
                try:
                    values,_,_=fit(cohort,part,algorithm,arm,device,seed+part.inner)
                    row.update(state="ok",**values)
                except Exception as exc:
                    row.update(state="failed",reason=str(exc))
                records.append(row)
                progress(arm,part,row)
    evaluate_arms(base_arms())
    ranking=rank_inner(records,len(parts)-1)
    evaluate_arms(combinations(ranking))
    ranking=rank_inner(records,len(parts)-1)
    return records,ranking
