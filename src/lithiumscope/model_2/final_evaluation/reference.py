"""Reuse completed, sealed refinement evidence; never replay outer estimator fits."""
import numpy as np
import pandas as pd

from lithiumscope.core.execution.checkpoint_paths import checkpoint_artifact

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.execution.checkpoints import read_checkpoint_evidence
from lithiumscope.model_2.preparation.targeted.evidence import read_json
from lithiumscope.model_2.fine_tuning.reference import (
    FAMILIES,REFERENCES,source_directory,seal_reference,verify_reference_data,
    check_oof_identity,oof_path,partition_identity,
)
from lithiumscope.model_2.methodology.evaluation.decision import freeze_inner_oof_threshold


def seal_inputs(original_id,refined_id,prepared,cfg,closure):
    original=seal_reference(original_id,prepared,cfg,closure)
    run=source_directory(refined_id)
    record=read_json(run/"run.json")
    summary=record["summary"]
    if (record["state"]!="completed" or record["model_group"]!="model_2"
            or record["run_id"]!=refined_id or summary.get("run_kind")!="fine_tuning"
            or summary.get("reference_run")!=original_id or summary.get("failed_algorithms")
            or summary.get("winner") not in FAMILIES or summary["dataset_sha256"]!=original["dataset_sha256"]):
        raise ValueError("Expected the approved completed M2 refinement")
    archived=read_json(run/"manifests/refinement_reference.json")
    if archived["reference"]!=original:
        raise ValueError("Original competition evidence changed since refinement")
    if (file_sha256(run/"manifests/targeted_preparation.json")!=file_sha256(prepared/"manifest.json")
            or read_json(run/"manifests/approved_treatment_policy.json")!=closure
            or file_sha256(run/"config/model_2.yaml")!=original["files"]["config/model_2.yaml"]
            or partition_identity(read_json(run/"manifests/scientific_folds.json"))!=partition_identity(read_json(prepared/"folds.json"))):
        raise ValueError("Refinement prepared cohort or protocol differs")
    paths=[run/"run.json",run/"config/model_2.yaml",run/"manifests/refinement_reference.json",
        run/"manifests/refinement_effective_optimization.json",run/"manifests/targeted_preparation.json",
        run/"manifests/approved_treatment_policy.json",run/"manifests/scientific_folds.json",
        run/"manifests/winner_final_params.json",run/"manifests/refinement_final_calibration.json",
        run/"tables/winner_operating_development_oof.csv",run/"tables/competition_ranking.csv",
        *[oof_path(run,a) for a in REFERENCES],
        *[run/"tables"/f"fold_metrics_{a}.csv" for a in FAMILIES],
        *[run/"tables"/f"inner_operating_{a}.csv" for a in FAMILIES]]
    for algorithm in FAMILIES:
        folder=run/"checkpoints"/algorithm
        paths.extend([folder/"checkpoint_identity.json",*[checkpoint_artifact(folder,f"fold_{i:02d}.json") for i in range(1,len(read_json(prepared/"folds.json"))+1)]])
    refined={"run_id":refined_id,"dataset_sha256":summary["dataset_sha256"],
        "training_signature":summary["training_signature"],
        "files":{p.relative_to(run).as_posix():file_sha256(p) for p in paths}}
    return {"original":original,"refined":refined,"refinement_policy":archived["policy"]}


def verify_inputs(inputs,manifest,data):
    original=verify_reference_data(inputs["original"],manifest,data)
    refined=verify_reference_data(inputs["refined"],manifest,data)
    return original,refined


def verify_inner(table,manifest,data,train,reserved,cut,inner_folds):
    table=table.sort_values("row_index").reset_index(drop=True)
    frozen=freeze_inner_oof_threshold(table[["row_index","group","inner_fold","y_true","score"]],
        permitted_outer_train_indices=train,reserved_outer_test_indices=reserved)
    if frozen.inner_folds!=inner_folds:
        raise ValueError("Unexpected archived inner fold count")
    if (not np.array_equal(table.group.astype(str),data.groups.iloc[table.row_index].astype(str))
            or not np.array_equal(table.y_true,(manifest.Li_icpms.iloc[table.row_index]>=cut).astype(int))):
        raise ValueError("Archived inner group or fold-specific Li label differs")
    # The sealed checkpoint is authoritative for historical fold membership.
    # Recomputing GroupKFold can change the assignment across sklearn versions.
    # freeze_inner_oof_threshold already verifies exact QA TRAIN coverage,
    # absence of reserved rows, whole-group isolation and two-class validation.
    if set(table.inner_fold)!=set(range(1,inner_folds+1)):
        raise ValueError("Invalid archived inner fold identifiers")
    for number in range(1,inner_folds+1):
        if table.loc[table.inner_fold.ne(number),"y_true"].nunique()!=2:
            raise ValueError("Archived complementary TRAIN lacks both classes")
    return table,frozen


def read_inner(run,algorithm,number,fold,manifest,data,inner_folds):
    train=fold.train_idx[data.quality_mask[fold.train_idx]]
    folder=run/"checkpoints"/algorithm
    marker=read_checkpoint_evidence(folder/"checkpoint_identity.json")
    checkpoint=read_checkpoint_evidence(checkpoint_artifact(folder,f"fold_{number:02d}.json"))
    if (marker["algorithm"]!=algorithm or checkpoint["_evaluation_identity"]!=marker["identity"]
            or checkpoint["fold"]!=number or checkpoint["test_indices"]!=fold.test_idx.tolist()):
        raise ValueError("Archived refinement checkpoint identity differs")
    inner,frozen=verify_inner(pd.DataFrame(checkpoint["operating_inner_predictions"]),manifest,data,
        train,fold.test_idx,fold.label_threshold_ppm,inner_folds)
    archived=pd.read_csv(run/"tables"/f"inner_operating_{algorithm}.csv",dtype={"group":str})
    archived=archived.loc[archived.outer_fold.eq(number)].sort_values("row_index").reset_index(drop=True)
    for col in ("row_index","inner_fold","y_true"):
        if not np.array_equal(inner[col],archived[col]):
            raise ValueError("Archived checkpoint and inner CSV differ")
    if not np.array_equal(inner.group.astype(str),archived.group.astype(str)) or not np.allclose(inner.score,archived.score,rtol=0,atol=1e-12):
        raise ValueError("Archived checkpoint and inner CSV scores differ")
    outer=pd.read_csv(oof_path(run,algorithm))
    if (not np.allclose(outer.prospectivity_score.iloc[fold.test_idx],checkpoint["predictions"],rtol=0,atol=1e-12)
            or not np.allclose(outer.operating_threshold.iloc[fold.test_idx],frozen.selection.threshold,rtol=0,atol=1e-12)):
        raise ValueError("Archived outer scores or operating threshold differ")
    return train,inner
