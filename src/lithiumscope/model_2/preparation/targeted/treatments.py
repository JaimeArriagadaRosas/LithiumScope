"""Deterministic treatment evidence and anchored spatial preflight, with no estimator fits."""
import numpy as np
import pandas as pd

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_table,write_json
from lithiumscope.model_2.validation.spatial import make_anchored_scientific_folds,make_scientific_folds
from .evidence import read_json

ALIASES=tuple("nir_swir22_nd_"+s for s in ("mean","std","p10","p50","p90","iqr"))
NDRE=("ndre1_refl_","ndre2_refl_")


def treatment_tables(directory,manifest,frame,quality,cfg):
    for name in ALIASES:
        if not np.allclose(frame[name],frame[name.replace("nir_swir22_nd_","nbr_")],rtol=1e-12,atol=1e-12):
            raise ValueError("Expected exact redundant spectral alias differs")
    sites=manifest.latitude.round(5).astype(str)+"|"+manifest.longitude.round(5).astype(str)
    review=pd.DataFrame({"sample_id":manifest.sample_id,"site":sites,"li_ppm":manifest.Li_icpms,
        "train_eligible":quality.train_eligible,"site_rows":sites.map(sites.value_counts())})
    review["fixed_class"]=review.li_ppm.ge(21.6)
    review["site_conflict"]=review.site.map(review.groupby("site").fixed_class.nunique()).gt(1)
    review["site_weight_reference"]=1/review.site_rows
    # Reference weights and medians are descriptive; must be recomputed on eligible TRAIN in each fold.
    review["site_median_reference"]=review.site.map(review.groupby("site").li_ppm.median())
    write_table(directory/"site_treatment_review.csv",review)
    desc=[]
    for name in [c for c in frame if c.startswith(NDRE)]:
        v=frame[name].to_numpy(float)
        desc.append({"feature":name,"min":float(v.min()),"max":float(v.max()),"p01":float(np.quantile(v,.01)),
            "p99":float(np.quantile(v,.99)),"outside_abs_one":int((np.abs(v)>1).sum())})
    write_table(directory/"ndre_stability_review.csv",pd.DataFrame(desc))
    write_json(directory/"treatment_plan.json",{"input_features":170,"deduplicated_features":164,
        "redundant_aliases":list(ALIASES),"planned_representations":["v4","v4_deduplicated","v3_126","kbest48"],
        "site_treatments":["original","inverse_site_count_train_only","site_median_train_only"],
        "ndre_stability":"diagnostic_only_no_global_clipping","site_treatment_selection":"compare_prepared_alternatives_during_training",
        "outer_test_rows_removed":0,"model_fits":0})


def validate_partitions(directory,manifest,frame,quality,cfg):
    n=int(cfg["training"]["frozen_expected_rows"])
    anchor=cfg["validation"]["anchor_legacy"]
    path=PROJECT_ROOT/anchor["folds_file"]
    if file_sha256(path)!=anchor["folds_sha256"]:
        raise ValueError("Historical fold snapshot changed")
    old=read_json(path)
    q=float(cfg["model"]["high_lithium_quantile"])
    fixed=cfg["model"].get("fixed_threshold_ppm")
    if len(frame)>n:
        folds=make_anchored_scientific_folds(frame.Li_icpms,frame.spatial_group,old,baseline_count=n,allow_existing_groups=True,quantile=q,fixed_threshold_ppm=fixed)
    else:
        folds=make_scientific_folds(frame.Li_icpms,frame.spatial_group,n_splits=len(old),quantile=q,fixed_threshold_ppm=fixed)
    for i,(fold,ref) in enumerate(zip(folds,old,strict=True)):
        if not np.array_equal(fold.test_idx[fold.test_idx<n],np.asarray(ref["test_indices"])):
            raise ValueError(f"Historical test assignment differs: {i+1}")
        if np.unique(fold.y_train[quality.train_eligible.to_numpy(bool)[fold.train_idx]]).size!=2:
            raise ValueError("Prepared eligible TRAIN lacks class support")
    from lithiumscope.core.scientific.evaluation.spatial_audit import audit_spatial_folds
    summary,nearest=audit_spatial_folds(manifest,frame.spatial_group,[(f.train_idx,f.test_idx) for f in folds],
        eligible=quality.train_eligible.to_numpy(bool),patch_side_m=640,minimum_distance_m=0)
    if summary.possible_patch_overlap_test_rows.sum()!=0:
        raise ValueError("Prepared cohort introduces potential outer patch overlap")
    write_table(directory/"outer_spatial_summary.csv",summary)
    write_table(directory/"outer_spatial_nearest.csv",nearest)
    write_json(directory/"folds.json",[{"fold":i,"train_indices":f.train_idx.tolist(),"test_indices":f.test_idx.tolist(),
        "label_threshold_ppm":f.label_threshold_ppm} for i,f in enumerate(folds,1)])
    return folds


def train_site_plan(manifest,frame,quality,positions,*,fold,inner,threshold):
    """Compute site weights/medians on eligible fitting rows only; never relabel held-out rows."""
    positions=np.asarray(positions,dtype=int)
    positions=positions[quality.train_eligible.to_numpy(bool)[positions]]
    table=manifest.iloc[positions][["sample_id","latitude","longitude","Li_icpms"]].copy()
    table["position"]=positions
    table["site"]=table.latitude.round(5).astype(str)+"|"+table.longitude.round(5).astype(str)
    table["outer_fold"]=fold
    table["inner_fold"]=inner
    table["threshold_ppm"]=threshold
    table["original_label"]=table.Li_icpms.ge(threshold).astype(int)
    table["site_count"]=table.groupby("site").sample_id.transform("size")
    table["site_weight"]=1/table.site_count
    table["site_median_ppm"]=table.groupby("site").Li_icpms.transform("median")
    table["site_median_label"]=table.site_median_ppm.ge(threshold).astype(int)
    table["site_representative"]=~table.site.duplicated()
    signature=pd.util.hash_pandas_object(frame.iloc[positions,2:],index=False).to_numpy()
    table["signature"]=signature
    table["aggregation_safe"]=table.site.map(table.groupby("site").signature.nunique()).eq(1)
    table["aggregate_selected"]=table.site_representative & table.aggregation_safe
    return table.drop(columns=["signature"])


def write_fold_treatments(directory,manifest,frame,quality,cfg,folds):
    from sklearn.model_selection import GroupKFold
    parts=[]
    q=float(cfg["model"]["high_lithium_quantile"])
    fixed=cfg["model"].get("fixed_threshold_ppm")
    eligible=quality.train_eligible.to_numpy(bool)
    for i,outer in enumerate(folds,1):
        parts.append(train_site_plan(manifest,frame,quality,outer.train_idx,fold=i,inner=0,
            threshold=outer.label_threshold_ppm))
        fit=outer.train_idx[eligible[outer.train_idx]]
        groups=frame.spatial_group.iloc[fit]
        for j,(train,valid) in enumerate(GroupKFold(int(cfg["validation"]["inner_folds"])).split(fit,groups=groups),1):
            positions=fit[train]
            threshold=float(fixed) if fixed is not None else float(frame.Li_icpms.iloc[positions].quantile(q))
            parts.append(train_site_plan(manifest,frame,quality,positions,fold=i,inner=j,threshold=threshold))
    final=np.flatnonzero(eligible)
    threshold=float(fixed) if fixed is not None else float(frame.Li_icpms.quantile(q))
    parts.append(train_site_plan(manifest,frame,quality,final,fold=0,inner=0,threshold=threshold))
    groups=frame.spatial_group.iloc[final]
    for j,(train,valid) in enumerate(GroupKFold(int(cfg["validation"]["inner_folds"])).split(final,groups=groups),1):
        positions=final[train]
        cut=float(fixed) if fixed is not None else float(frame.Li_icpms.iloc[positions].quantile(q))
        parts.append(train_site_plan(manifest,frame,quality,positions,fold=0,inner=j,threshold=cut))
    table=pd.concat(parts,ignore_index=True)
    write_table(directory/"fold_site_treatments.csv",table)
    summary=table.groupby(["outer_fold","inner_fold"]).agg(rows=("position","size"),sites=("site","nunique"),
        weight_sum=("site_weight","sum"),safe_aggregate_rows=("aggregate_selected","sum"),
        aggregation_unsafe_rows=("aggregation_safe",lambda x:int((~x).sum()))).reset_index()
    write_table(directory/"fold_site_treatment_summary.csv",summary)
    return table
