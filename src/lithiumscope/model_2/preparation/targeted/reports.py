"""Diagnostics on the prepared cohort, never confuse it with the archived 783 cohort."""
import numpy as np
import pandas as pd
from lithiumscope.model_2.evaluation.saved_oof import metrics,save_json


def prepared_science_report(manifest_path,manifest,folds,y,scores,output):
    qa=pd.read_csv(manifest_path.parent/"quality.csv")
    if list(qa.sample_id)!=list(manifest.sample_id):
        raise ValueError("Prepared QA and OOF sample alignment differ")
    masks={"all":np.ones(len(qa),bool),"historical":qa.source_cohort.eq("historical").to_numpy(),
        "provisional":qa.source_cohort.eq("GEOROC_provisional").to_numpy(),
        "QA95_pass":qa.train_eligible.to_numpy(bool),"QA95_failed_test_retained":~qa.train_eligible.to_numpy(bool)}
    rows=[]
    for name,values in scores.items():
        for subset,mask in masks.items():
            if mask.any() and np.unique(y[mask]).size==2:
                rows.append({"algorithm":name,"subset":subset,"rows":int(mask.sum()),**metrics(y[mask],values[mask])})
    pd.DataFrame(rows).to_csv(output/"prepared_stratified_metrics.csv",index=False)
    qa.assign(outer_fold=folds,y_true=y).to_csv(output/"prepared_sample_audit.csv",index=False)
    result={"state":"complete","historical_rows":int(masks["historical"].sum()),
        "provisional_rows":int(masks["provisional"].sum()),"independent_holdout":False,
        "field_certified":False,"metrics_rows":len(rows)}
    save_json(output/"prepared_scientific_summary.json",result)
    return result
