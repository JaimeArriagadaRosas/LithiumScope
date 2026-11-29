"""Bridge the closed data contract and phase 4B without new data experiments."""
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.experiments.data_lab.evaluation.checkpoint import load_checkpoint, MANIFEST_SHA
from lithiumscope.experiments.data_lab.closure.runner import OUTPUTS
from lithiumscope.experiments.data_lab.preparation.evidence import BASE_SHA, checked_file, read

CLOSURE_RUN="closure_20261128T134024_875554Z_1299b8ff"
CLOSURE_SHA="31ebe1d061e702f8c7b1d97409c00e4f6c9cb267981f44d24944109759f69bc9"
RECENT_RF="rf_recent_reference"


def verify_cohort(prepared,data,plan,spatial):
    """Compare the live canonical input and historical folds to the frozen snapshot."""
    x,y,g,sources,eligible,numeric,categorical=data
    if (not eligible.all() or list(prepared.schema.numeric)!=numeric
            or list(prepared.schema.categorical)!=categorical):
        raise ValueError("Canonical feature contract changed")
    pd.testing.assert_frame_equal(prepared.x.set_axis(prepared.x.index.astype(str)),x,
                                  check_dtype=False,check_exact=True)
    for actual,expected in ((prepared.y,y),(prepared.groups,g)):
        a=actual.set_axis(actual.index.astype(str))
        pd.testing.assert_series_equal(a,expected,check_dtype=False,check_names=False,check_exact=True)
    if len(spatial)!=len(plan):
        raise ValueError("Historical spatial fold count differs")
    for (a,b),(tr,te,_) in zip(spatial,plan,strict=True):
        if not np.array_equal(np.sort(a),np.sort(tr)) or not np.array_equal(np.sort(b),np.sort(te)):
            raise ValueError("Historical spatial fold memberships differ from reviewed preparation")


def read_closure(root,preparation,data,plan):
    folder=Path(root)/"model_1/data_preparation/closure"/CLOSURE_RUN
    manifest=read(checked_file(folder/"manifest.json",CLOSURE_SHA))
    if (manifest["state"]!="complete" or manifest["source_sha256"]!=BASE_SHA
            or manifest["preparation_manifest_sha256"]!=MANIFEST_SHA
            or manifest["development_protocol"]!=preparation["development_protocol"]
            or manifest["new_fits_successful"]!=100 or manifest["archived_fits_reused"]!=240
            or manifest["new_rows_approved"]!=0 or manifest["production_changed"] is not False
            or manifest["promotion"] is not False or set(manifest["artifacts"])!=OUTPUTS):
        raise ValueError("Reviewed data closure differs")
    for name,digest in manifest["artifacts"].items():
        checked_file(folder/name,digest)
    decisions=pd.read_csv(folder/"treatment_decisions.csv")
    if len(decisions)!=4 or not decisions.recommendation.eq("retain_control_no_promotion").all() or not decisions.approved_for_production.eq(False).all():
        raise ValueError("Unexpected treatment decision in closed data evidence")
    x,y,g,sources,_,_,_=data
    p=pd.read_csv(folder/"outer_predictions.csv",dtype={"row_id":str},float_precision="round_trip")
    p=p.loc[p.algorithm.eq("random_forest")&p.arm.eq("reference")&p.inner_fold.eq(0)].copy()
    if len(p)!=len(x) or not p.row_id.is_unique:
        raise ValueError("Recent RF control identity incomplete")
    for fold,(_,te,_) in enumerate(plan,1):
        rows=p.loc[p.outer_fold.eq(fold)]
        ids=x.index[te].astype(str)
        if set(rows.row_id)!=set(ids) or len(rows)!=len(ids):
            raise ValueError("Recent RF control fold differs")
        rows=rows.set_index("row_id").reindex(ids)
        if (not np.array_equal(rows.actual,y.iloc[te])
                or not np.array_equal(rows.group.astype(str),g.iloc[te].astype(str))
                or not np.array_equal(rows.source.astype(str),sources.iloc[te].astype(str))
                or not np.isfinite(rows.prediction).all() or rows.prediction.lt(0).any()):
            raise ValueError("Recent RF control values differ")
    rmse=float(np.sqrt(np.mean((p.actual-p.prediction)**2)))
    if not np.isclose(rmse,141.5100287703,rtol=0,atol=1e-8):
        raise ValueError("Recent RF control RMSE differs")
    ref=p.rename(columns={"outer_fold":"fold","actual":"truth"})
    ref["protocol"]="spatial"
    ref["policy"]=RECENT_RF
    membership=pd.read_csv(folder/"publication_membership.csv",dtype={"row_id":str})
    if (len(membership)!=len(x) or not membership.row_id.is_unique
            or set(membership.row_id)!=set(x.index.astype(str))
            or not membership.independence_certified.eq(False).all()):
        raise ValueError("Publication sidecar membership differs")
    membership=membership.set_index("row_id").reindex(x.index.astype(str))
    aliases=[set(str(a).split(" | ")) if available else set()
             for a,available in zip(membership.aliases,membership.reference_available,strict=True)]
    if any("nan" in a or "" in a for a in aliases):
        raise ValueError("Invalid known publication alias")
    diagnostic=[]
    for fold,(tr,te,_) in enumerate(plan,1):
        train_refs=set().union(*(aliases[j] for j in tr))
        for j in te:
            status=("unknown" if not aliases[j] else "known_overlap" if aliases[j]&train_refs else "no_known_overlap")
            diagnostic.append({"row_id":str(x.index[j]),"fold":fold,"publication_status":status,
                               "source":str(sources.iloc[j]),"independence_certified":False})
    return ref,pd.DataFrame(diagnostic),{"closure_run":CLOSURE_RUN,"closure_manifest_sha256":CLOSURE_SHA,
        "preparation_manifest_sha256":MANIFEST_SHA,"development_protocol":preparation["development_protocol"],
        "canonical_contract_verified":True,"recent_rf_rmse":rmse,"publication_identity_certified":False,
        "historical_lineage_certified":False,"independent_holdout":False}


def verify_checkpoint(source,prepared,spatial,*,root=RESULTS_DIR):
    _,manifest,data,plan,_=load_checkpoint(source,root=root)
    verify_cohort(prepared,data,plan,spatial)
    return read_closure(root,manifest,data,plan)
