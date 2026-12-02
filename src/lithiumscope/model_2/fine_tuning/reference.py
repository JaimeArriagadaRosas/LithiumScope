"""Freeze the approved completed competition and check its paired evaluation identity."""
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.core.scientific.evaluation.classification_metrics import classification_metrics
from lithiumscope.model_2.preparation.targeted.evidence import read_json
from .policy import FAMILIES

GEO="geographic_baseline"
REFERENCES=(*FAMILIES,GEO)


def oof_path(run,algorithm):
    return run/"tables"/(f"oof_predictions_{algorithm}.csv" if algorithm!=GEO else "geographic_baseline_oof.csv")


def source_directory(run_id,results=RESULTS_DIR):
    if not isinstance(run_id,str) or not run_id.startswith("training_") or Path(run_id).name!=run_id or "/" in run_id or chr(92) in run_id:
        raise ValueError("Invalid M2 reference run identity")
    root=(Path(results)/"model_2/runs").resolve()
    run=(root/run_id).resolve()
    if run.parent!=root or not run.is_dir():
        raise ValueError("Approved M2 competition not found: "+run_id)
    return run


def partition_identity(records):
    return [{k:r[k] for k in ("fold","train_indices","test_indices","label_threshold_ppm")} for r in records]


def seal_reference(run_id,prepared,cfg,closure):
    run=source_directory(run_id)
    record=read_json(run/"run.json")
    summary=record["summary"]
    if (record["run_id"]!=run_id or record["model_group"]!="model_2" or record["state"]!="completed"
            or summary.get("run_kind","competition")!="competition" or summary["failed_algorithms"]
            or summary.get("winner") not in FAMILIES):
        raise ValueError("Reference must be the completed approved M2 competition")
    if file_sha256(prepared/"prepared_manifest.csv")!=summary["dataset_sha256"]:
        raise ValueError("Reference dataset digest differs from prepared cohort")
    if file_sha256(run/"manifests/targeted_preparation.json")!=file_sha256(prepared/"manifest.json"):
        raise ValueError("Reference preparation differs")
    if read_json(run/"manifests/approved_treatment_policy.json")!=closure:
        raise ValueError("Reference closure differs")
    snapshot=run/"config/model_2.yaml"
    if file_sha256(snapshot)!=summary["config_hashes"]["model_2.yaml"] or yaml.safe_load(snapshot.read_text(encoding="utf-8"))!=cfg:
        raise ValueError("Reference training configuration differs")
    original=read_json(run/"manifests/scientific_folds.json")
    if partition_identity(original)!=partition_identity(read_json(prepared/"folds.json")):
        raise ValueError("Reference spatial partitions or endpoints differ")
    paths=[run/"run.json",snapshot,run/"manifests/targeted_preparation.json",
        run/"manifests/approved_treatment_policy.json",run/"manifests/scientific_folds.json",
        run/"tables/competition_ranking.csv",run/"tables/old_release_protocol_comparison_706.csv",
        *[oof_path(run,a) for a in REFERENCES],*[run/"tables"/f"fold_metrics_{a}.csv" for a in FAMILIES]]
    return {"run_id":run_id,"dataset_sha256":summary["dataset_sha256"],"training_signature":summary["training_signature"],
        "files":{p.relative_to(run).as_posix():file_sha256(p) for p in paths},
        "scope":"paired_reused_development_not_independent_holdout"}


def verify_seal(reference):
    run=source_directory(reference["run_id"])
    if any(file_sha256(run/name)!=digest for name,digest in reference["files"].items()):
        raise ValueError("Approved M2 reference evidence changed")
    return run


def check_oof_identity(table,manifest,data):
    n=len(manifest)
    thresholds={i:f.label_threshold_ppm for i,f in enumerate(data.scientific_folds,1)}
    if (len(table)!=n or table.row_position.tolist()!=list(range(n))
            or list(table.sample_id.astype(str))!=list(manifest.sample_id.astype(str))
            or list(table.spatial_group.astype(str))!=list(data.groups.astype(str))
            or not np.array_equal(table.outer_fold,data.fold_ids)
            or not np.array_equal(table.y_true,data.y)
            or not np.array_equal(table.eligible_for_training,data.quality_mask)
            or not np.allclose(table.li_ppm,manifest.Li_icpms,rtol=0,atol=1e-10)
            or not np.allclose(table.label_threshold_ppm,data.fold_ids.map(thresholds),rtol=0,atol=1e-10)):
        raise ValueError("Reference OOF identity differs from paired spatial protocol")
    classification_metrics(table.y_true,table.prospectivity_score)


def verify_reference_data(reference,manifest,data):
    run=verify_seal(reference)
    record=read_json(run/"run.json")
    events={e["algorithm"]:e["metrics"] for e in record["events"] if e["event"]=="algorithm_completed"}
    ranking=pd.read_csv(run/"tables/competition_ranking.csv").set_index("algorithm")
    if not ranking.index.is_unique:
        raise ValueError("Duplicate reference ranking identity")
    for algorithm in REFERENCES:
        table=pd.read_csv(oof_path(run,algorithm))
        check_oof_identity(table,manifest,data)
        if algorithm in FAMILIES:
            actual=classification_metrics(table.y_true,table.prospectivity_score)
            folds=pd.read_csv(run/"tables"/f"fold_metrics_{algorithm}.csv")
            if folds.fold.tolist()!=list(range(1,len(data.scientific_folds)+1)):
                raise ValueError("Reference fold metrics differ")
            for key in ("roc_auc","average_precision","brier_score"):
                if (not np.isclose(actual[key],events[algorithm][key],rtol=0,atol=1e-10)
                        or not np.isclose(folds[key].mean(),ranking.loc[algorithm,key+"_mean"],rtol=0,atol=1e-10)):
                    raise ValueError("Reference numerical evidence differs: "+algorithm)
    return run
