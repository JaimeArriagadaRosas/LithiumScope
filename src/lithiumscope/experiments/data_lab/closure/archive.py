"""Authenticate the exact locally reviewed 240-fit evaluation, never rerun it."""
import numpy as np
import pandas as pd

from ..preparation.evidence import BASE_SHA, checked_file, read
from ..evaluation.checkpoint import MANIFEST_SHA

RUN="evaluation_20261128T125620_027467Z_e44b6889"
SIGNATURE="48d847193183bb5f909857888b88fee866d9bd4aeb54041fb31127f19b53cb8f"
HASHES={
    "fits.csv":"0ef261f229afd870705aee0faf67199b010dcabef08dadeb34df0194780c74d3",
    "inner_selection.csv":"4484ffb1a1c594403bdf8e4f113633efe56bfa62bc267903c0d51d0d093b71be",
    "outer_predictions.csv":"0b5f38daa74c9d7710636670447cee2c3e4d1c9d17eb9ba811cf988e3ac7bbf8",
    "paired_fold_deltas.csv":"3dcc95227f0ae179bd6d3e1be8b053f81de97c102d8c140750d8a4f09c4aaf96",
    "predictions.csv":"76b5be426429d5fc53fbc11304a0c488450cf05da1fa2877a99fdf6fb8fb1253",
    "publication_overlap.csv":"aed468436b3dea7e7d871924d61fe97dec14295aea9f6dad835e228865b14a11",
    "publication_overlap_summary.csv":"59e0967141bd7b6337599126c03f0f253d9afef464ac4f273c761bfa88361bc3",
    "segments.csv":"3a82bcbe06edc73dc91b46f294d9ae62bdd68e8ca912bea78e4b8fe527a48da6",
    "summary.csv":"62a91873d451f558ee97443a9dd6e05ae140b3eb370527c0454971e862485d5f",
}


def load_archive(root, preparation, data, plan):
    folder=root/"model_1/data_preparation/evaluation"/RUN
    m=read(folder/"manifest.json")
    if (m["signature"]!=SIGNATURE or m["state"]!="complete"
            or m["source_sha256"]!=BASE_SHA or m["preparation_manifest_sha256"]!=MANIFEST_SHA
            or m["prepared_identity"]!=preparation["prepared_identity"]
            or m["development_protocol"]!=preparation["development_protocol"]
            or m["artifacts"]!=HASHES or m["successful_fits"]!=240 or m["failed_fits"]!=0
            or m["promotion"] is not False or m["production_changed"] is not False):
        raise ValueError("Archived evaluation identity differs from reviewed evidence")
    for name,digest in HASHES.items():
        checked_file(folder/name,digest)
    pred=pd.read_csv(folder/"predictions.csv",dtype={"row_id":str},float_precision="round_trip")
    fits=pd.read_csv(folder/"fits.csv")
    keys=["algorithm","arm","outer_fold","inner_fold"]
    expected={(a,b,k,i) for a in ("hist_gradient_boosting","random_forest")
              for b in ("reference","without_categories","ilr_oxides","chemistry_missing_indicators")
              for k,(_,_,inner) in enumerate(plan,1) for i in range(len(inner)+1)}
    if (len(fits)!=240 or set(map(tuple,fits[keys].values))!=expected
            or not fits.state.eq("ok").all() or pred.duplicated(keys+["row_id"]).any()
            or set(map(tuple,pred[keys].drop_duplicates().values))!=expected):
        raise ValueError("Archived fit identities differ")
    x,y,groups,sources,_,_,_=data
    for (_,_,fold,i),rows in pred.groupby(keys):
        tr,te,inner=plan[int(fold)-1]
        held=te if i==0 else inner[int(i)-1][1]
        ids=x.index[held].astype(str)
        ordered=rows.set_index("row_id").reindex(ids)
        if (len(rows)!=len(ids) or set(rows.row_id)!=set(ids)
                or not np.array_equal(ordered.actual.to_numpy(float),y.iloc[held].to_numpy(float))
                or not np.isfinite(ordered.prediction).all()
                or not np.array_equal(ordered.group.astype(str),groups.iloc[held].astype(str))
                or not np.array_equal(ordered.source.astype(str),sources.iloc[held].astype(str))):
            raise ValueError("Archived predictions are not paired with frozen cohort")
    return folder,m,pred
