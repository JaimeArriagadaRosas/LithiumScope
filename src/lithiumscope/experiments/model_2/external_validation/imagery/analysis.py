"""Consolidate exploratory external batch without making verified accuracy claims."""
from pathlib import Path
from lithiumscope.experiments.data_lab.source_studies.georoc.protocol import EXPERIMENT_ROOT
import json
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score,average_precision_score,balanced_accuracy_score
B=(EXPERIMENT_ROOT / "background_georoc_exploratory")
def summarize_registered(directory: Path):
 """Count verified exploratory outputs without estimating external accuracy."""
 from lithiumscope.results.atomic_exports import write_json
 from lithiumscope.core.reproducibility.hashing import file_sha256
 from lithiumscope.core.reproducibility import canonical_json_hash
 import re
 directory=Path(directory)
 plan=json.loads((directory/"plan.json").read_text(encoding="utf-8"))
 identity=canonical_json_hash(plan)
 if directory.name!=identity:
  raise ValueError("Experiment plan identity mismatch")
 sites=pd.read_csv(directory/"coordinate_plan.csv")
 ledger=pd.read_csv(directory/"candidate_ledger.csv")
 manifest=pd.read_csv(directory/"patch_manifest.csv")
 if not manifest.image_id.is_unique or not set(manifest.image_id)<=set(sites.image_id) or not sites.image_id.map(lambda s:bool(re.fullmatch(r"coord_[0-9a-f]{24}",str(s)))).all():
  raise ValueError("Unexpected image manifest identities")
 verified=manifest.loc[manifest.state.eq("verified")]
 scored=0
 for item in verified.itertuples(index=False):
  site=directory/"sites"/item.image_id
  record=json.loads((site/"result.json").read_text(encoding="utf-8"))
  expected={"patch.npy","patch.json","patch.scl.npy","patch.scene-audit.json","image_scenario_metrics.csv"}
  if record.get("signature")!=canonical_json_hash({"run":identity,"site":item.image_id}) or set(record.get("hashes",{}))!=expected or any(file_sha256(site/name)!=digest for name,digest in record["hashes"].items()):
   raise ValueError("Registered site evidence changed")
  if record["baseline_status"]!=item.baseline_status:
   raise ValueError("Manifest baseline status differs from verified result")
  scored+=record["baseline_status"]=="SCORED"
 selected=ledger.loc[ledger.plan_state.eq("selected")]
 report={"sites_planned":len(sites),"sites_processed":len(manifest),"sites_verified":len(verified),
         "sites_scored":int(scored),"sites_pending":len(sites)-len(manifest),
         "sample_rows_selected":len(selected),"sample_rows_scored":int(selected.image_id.isin(verified.loc[verified.baseline_status.eq("SCORED"),"image_id"]).sum()),
         "external_accuracy_certified":False,"external_accuracy_metrics":None}
 write_json(directory/"exploratory_summary.json",report)
 return report


def main():
 m=pd.read_csv(B/"patch_manifest.csv")
 samples=pd.read_csv(B/"sample_image_map.csv")
 records=[]
 for row in m.itertuples():
  f=B/"scores"/row.image_id/"image_scenario_metrics.csv"
  if not f.exists():continue
  x=pd.read_csv(f)
  base=x.loc[x.scenario.eq("baseline") & x.status.eq("SCORED")]
  if len(base)!=1: continue
  records.append({"image_id":row.image_id,"score":float(base.iloc[0].score),
      "ood_fraction":float(base.iloc[0].ood_fraction),
      "scenario_rows":len(x),"scenario_scored":int(x.status.eq("SCORED").sum()),
      "scenario_abstained":int(x.status.ne("SCORED").sum()),
      "scenario_mean_abs_shift":float(pd.to_numeric(x.absolute_score_shift,errors="coerce").mean())})
 scores=pd.DataFrame(records,columns=["image_id","score","ood_fraction","scenario_rows","scenario_scored","scenario_abstained","scenario_mean_abs_shift"])
 sm=samples.merge(m[["image_id","status","scene_id","scene_datetime","local_cloud_fraction"]],on="image_id",validate="many_to_one").merge(scores,on="image_id",how="left",validate="many_to_one")
 sm["label_21_6"]=sm.li_ppm.ge(21.6).astype(int)
 sm["scored"]=sm.score.notna()
 sm.to_csv(B/"final_sample_scores.csv",index=False)
 scores.to_csv(B/"final_coordinate_scores.csv",index=False)
 valid=sm.loc[sm.scored].copy()
 # Sample- and location-weighted descriptive statistics are distinct due to duplicate sites.
 coord=valid.groupby("image_id").agg(score=("score","first"),
     contains_high=("label_21_6","max"),contains_low=("label_21_6",lambda s:int(s.eq(0).any())),
     n_samples=("sample_name","size")).reset_index()
 summary={"coordinates_total":len(m),"coordinates_scored":len(scores),
 "coordinates_unscored":int((~m.image_id.isin(scores.image_id)).sum()),
 "unscored_reason_counts":m.loc[~m.image_id.isin(scores.image_id),"status"].value_counts().to_dict(),
 "sample_rows_total":len(sm),"sample_rows_scored":len(valid),
 "sample_rows_not_scored":int((~sm.scored).sum()),
 "class_balance_all":sm.label_21_6.value_counts().sort_index().to_dict(),
 "class_balance_scored":valid.label_21_6.value_counts().sort_index().to_dict(),
 "coordinate_rows_with_high":int(coord.contains_high.sum()),
 "coordinate_rows_with_low":int(coord.contains_low.sum()),
 "coordinates_both_classes":int((coord.contains_high.eq(1)&coord.contains_low.eq(1)).sum()),
 "scenario_rows_total":int(scores.scenario_rows.sum()),
 "scenario_scored":int(scores.scenario_scored.sum()),
 "scenario_abstained":int(scores.scenario_abstained.sum()),
 "score_summary":valid.score.describe().to_dict(),
 "mean_ood_fraction":float(scores.ood_fraction.mean()),
 "external_validation_status":"EXPLORATORY_ONLY_NOT_VERIFIED"}
 if valid.label_21_6.nunique()==2:
  summary["naive_sample_roc_auc"]=float(roc_auc_score(valid.label_21_6,valid.score))
  summary["naive_sample_average_precision"]=float(average_precision_score(valid.label_21_6,valid.score))
  summary["naive_sample_balanced_accuracy_0_5"]=float(balanced_accuracy_score(valid.label_21_6,valid.score>=.5))
  summary["naive_sample_balanced_accuracy_historical_threshold"]=float(balanced_accuracy_score(valid.label_21_6,valid.score>=.0875222435003305))
 summary["caveats"]=["Repeated Li sample rows at a single satellite coordinate create pseudoreplication",
 "Sample labels were not independently approved","This is not an unbiased held-out external validation",
 "Some locations contain mixed Li labels and a single shared spectral score",
 "Threshold 0.08752 was tuned on historical OOF and was not independently calibrated"]
 (B/"final_exploratory_metrics.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf8")
 print("FINAL",json.dumps(summary,indent=2,ensure_ascii=False),flush=True)
if __name__=="__main__":
    from lithiumscope.core.logging.session import run_log
    with run_log("simulations","analyze_georoc_background"):
        main()
