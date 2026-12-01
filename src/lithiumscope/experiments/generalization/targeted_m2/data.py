"""Load the sealed M2 preparation without rebuilding or mutating any of its artifacts."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

from lithiumscope.model_2.preparation.targeted.evidence import read_json,require_ready,verify_bundle
from lithiumscope.model_2.preparation.targeted.preventive import load_alternative
from lithiumscope.model_2.preparation.targeted.feature_arms import apply_transform


@dataclass(frozen=True)
class Partition:
    fold: int
    inner: int
    fit: np.ndarray
    reserved: np.ndarray
    threshold: float


class PreparedCohort:
    def __init__(self,source,cfg):
        self.directory=require_ready(Path(source),cfg)
        self.record,self.frame,self.quality=verify_bundle(self.directory,Path(source),cfg)
        self.manifest=pd.read_csv(self.directory/"prepared_manifest.csv")
        self.x=self.frame.iloc[:,2:]
        self.li=self.frame.Li_icpms.to_numpy(float)
        self.groups=self.frame.spatial_group.to_numpy(str)
        self.eligible=self.quality.train_eligible.to_numpy(bool)
        self.historical_count=int(self.record["historical_rows"])
        self.plans=pd.read_csv(self.directory/"fold_site_treatments.csv")
        self.readiness=pd.read_csv(self.directory/"preventive_treatments.csv")
        self.partitions=self._partitions(cfg)
        self._validate_inventory()
        self.cache={}

    def _make(self,fold,inner,fit,reserved,threshold):
        fit=np.asarray(fit,int)
        reserved=np.asarray(reserved,int)
        if (np.intersect1d(fit,reserved).size or set(self.groups[fit])&set(self.groups[reserved])
                or not self.eligible[fit].all() or len(set(fit))!=len(fit)):
            raise ValueError("Invalid prepared spatial/QA partition")
        plan=self.plans.loc[self.plans.outer_fold.eq(fold)&self.plans.inner_fold.eq(inner)]
        if (not np.array_equal(plan.position.to_numpy(int),fit)
                or not np.allclose(plan.threshold_ppm,float(threshold),rtol=0,atol=1e-10)
                or not np.array_equal(plan.original_label.to_numpy(int),self.labels(fit,threshold))):
            raise ValueError(f"Prepared label/position contract differs: {fold}/{inner}")
        if set(self.labels(fit,threshold))!={0,1} or (len(reserved) and set(self.labels(reserved,threshold))!={0,1}):
            raise ValueError(f"Single-class prepared partition: {fold}/{inner}")
        return Partition(fold,inner,fit,reserved,float(threshold))

    def _partitions(self,cfg):
        fixed=cfg["model"].get("fixed_threshold_ppm")
        q=float(cfg["model"]["high_lithium_quantile"])
        n=int(cfg["validation"]["inner_folds"])
        saved=read_json(self.directory/"folds.json")
        if len(saved)!=int(cfg["validation"]["folds"]):
            raise ValueError("Prepared outer fold count differs")
        result={}
        seen=[]
        for f,row in enumerate(saved,1):
            if row["fold"]!=f:
                raise ValueError("Unexpected prepared fold numbering")
            tr,te=np.asarray(row["train_indices"],int),np.asarray(row["test_indices"],int)
            if len(set(tr)|set(te))!=len(self.x) or len(tr)+len(te)!=len(self.x):
                raise ValueError("Incomplete outer fold coverage")
            seen.extend(te.tolist())
            fit=tr[self.eligible[tr]]
            result[f]=[self._make(f,0,fit,te,row["label_threshold_ppm"])]
        if sorted(seen)!=list(range(len(self.x))):
            raise ValueError("Outer TEST coverage is not exactly once")
        final=np.flatnonzero(self.eligible)
        final_threshold=float(fixed if fixed is not None else np.quantile(self.li,q))
        result[0]=[self._make(0,0,final,[],final_threshold)]
        for f,parts in result.items():
            positions=parts[0].fit
            for i,(tr,va) in enumerate(GroupKFold(n).split(positions,groups=self.groups[positions]),1):
                fit,valid=positions[tr],positions[va]
                threshold=float(fixed if fixed is not None else np.quantile(self.li[fit],q))
                parts.append(self._make(f,i,fit,valid,threshold))
        return result

    def _validate_inventory(self):
        from lithiumscope.model_2.preparation.targeted.population_arms import ARMS
        from lithiumscope.model_2.preparation.targeted.feature_arms import FEATURE_ARMS
        expected={(f,part.inner,kind,arm) for f,parts in self.partitions.items() for part in parts
                  for kind,arms in (("population",ARMS),("features",FEATURE_ARMS)) for arm in arms}
        seen=set(zip(self.readiness.outer_fold,self.readiness.inner_fold,self.readiness.kind,self.readiness.arm))
        if seen!=expected or len(self.readiness)!=len(expected):
            raise ValueError("Prepared treatment inventory is incomplete")

    def labels(self,positions,threshold):
        return (self.li[np.asarray(positions,int)]>=threshold).astype(int)

    def ready(self,part,population,representation):
        t=self.readiness
        subset=t.loc[t.outer_fold.eq(part.fold)&t.inner_fold.eq(part.inner)&(
            (t.kind.eq("population")&t.arm.eq(population))|(t.kind.eq("features")&t.arm.eq(representation)))]
        return len(subset)==2 and subset.state.eq("complete").all()

    def alternative(self,part,kind,arm):
        key=(part.fold,part.inner,kind,arm)
        if key not in self.cache:
            self.cache[key]=load_alternative(self.directory,*key,part.fit)
        return self.cache[key]

    def arrays(self,part,population,representation):
        pop=self.alternative(part,"population",population)
        feature=self.alternative(part,"features",representation)
        if not np.array_equal(feature["y"],self.labels(part.fit,part.threshold)):
            raise ValueError("Prepared feature labels differ")
        if population!="site_median" and not np.array_equal(pop["y"],self.labels(pop["parent_a"],part.threshold)):
            raise ValueError("Prepared population labels differ")
        if not np.array_equal(self.groups[pop["parent_a"]],self.groups[pop["parent_b"]]):
            raise ValueError("Synthetic parents cross spatial groups")
        real=self.x.iloc[part.fit]
        if not np.allclose(feature["x"],apply_transform(feature,real),rtol=1e-9,atol=1e-9):
            raise ValueError("Stored spectral transform differs from its TRAIN matrix")
        fit=apply_transform(feature,pd.DataFrame(pop["x"],columns=self.x.columns))
        return fit,pop["y"],pop["weights"],feature["x"],apply_transform(feature,self.x.iloc[part.reserved]),pop
