"""Final calibration and immutable artifact recovery for refinement."""
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import MODELS_DIR
from lithiumscope.model_2.preparation.targeted.evidence import read_json
from lithiumscope.results.atomic_exports import write_json


def final_calibration(algorithm,device,seed,params,x,y,groups,*,indices,inner_folds,objective,context,row_context,policy):
    from .calibration import choose_calibration
    mode,frozen,table,evidence=choose_calibration(algorithm,device,seed,params,x,y,groups,
        row_indices=indices,reserved_indices=[],inner_folds=inner_folds,objective=objective,
        row_context=row_context,policy=policy)
    write_json(context.manifests/"refinement_final_calibration.json",evidence)
    print(f"Calibración final: {mode}",flush=True)
    return mode,frozen,table


def recover_candidate(run_id,contract):
    directory=MODELS_DIR/"model_2/trained"/run_id
    if not directory.exists():
        return None
    model=directory/"model.joblib"
    metadata=directory/"metadata.json"
    record=read_json(metadata)
    integrity=read_json(directory/"artifact_integrity.json")
    required={"model.joblib","metadata.json","final_fit_contract.json","training_config.yaml",
        "dataset_manifest.json","feature_schema.json"}
    if (not required<=set(integrity["files"]) or any(file_sha256(directory/name)!=digest for name,digest in integrity["files"].items())
            or record.get("run_id")!=run_id or record.get("activation_at_save")!="candidate"
            or record.get("final_fit_contract_sha256")!=contract["identity_sha256"]
            or record.get("model_sha256")!=file_sha256(model)
            or read_json(directory/"final_fit_contract.json")["identity_sha256"]!=contract["identity_sha256"]):
        raise ValueError("Existing refined candidate differs; refusing to replace it")
    return model,metadata
