"""Materialize only the recommended candidate, without replaying any outer training."""
from pathlib import Path
import numpy as np
import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import MODELS_DIR
from lithiumscope.core.scientific.data.pipeline_audit import stable_source_row_id
from lithiumscope.model_2.preparation.targeted.evidence import read_json
from lithiumscope.model_2.fine_tuning.finalization import recover_candidate
from lithiumscope.model_2.fine_tuning.calibration import choose_calibration
from lithiumscope.model_2.fine_tuning.policy import effective_optimization
from lithiumscope.model_2.training.calibration.operating import fit_policy
from lithiumscope.model_2.training.preprocessing.population_treatment import row_context,restrict_context
from lithiumscope.model_2.training.optimization.final_search import optimize_winner
from lithiumscope.model_2.training.factory import get_label
from lithiumscope.model_2.representation_names import spectral_name
from lithiumscope.results.atomic_exports import write_json,write_table
from .geography import GeographicReference,append_coordinates,geo_inner_oof,COORDINATES
from .fusion import SpectralGeographicEstimator,learn_fusion
from .reference import verify_inner


def verified_previous_candidate(run,summary):
    from lithiumscope.persistence.final_fit_contract import verify_frozen_fit
    folder=MODELS_DIR/"model_2/trained"/run.name
    files=read_json(folder/"artifact_integrity.json")["files"]
    required={"model.joblib","metadata.json","dataset_manifest.json","final_fit_contract.json","feature_schema.json","training_config.yaml"}
    if not required<=set(files) or any(Path(name).name!=name or file_sha256(folder/name)!=digest for name,digest in files.items()):
        raise ValueError("Previous refined artifact integrity differs")
    metadata=read_json(folder/"metadata.json")
    contract=read_json(folder/"final_fit_contract.json")
    verified=verify_frozen_fit(contract)
    if (metadata["algorithm"]!=summary["winner"] or metadata["run_id"]!=run.name
            or metadata["model_sha256"]!=files["model.joblib"] or metadata["final_fit_contract_sha256"]!=contract["identity_sha256"]
            or verified["training_signature"]!=summary["training_signature"]
            or verified["dataset_sha256"]!=summary["dataset_sha256"] or not metadata["experimental_only"]):
        raise ValueError("Refined artifact identity differs")
    return folder/"model.joblib",metadata,contract


def final_spectral(context,refined,family,cfg,data,manifest,device,inputs,indices):
    x=data.x.iloc[indices];y=data.y_full.iloc[indices];groups=data.groups.iloc[indices]
    local=restrict_context(row_context(manifest,data.x,data.groups),x)
    seed=int(cfg["model"]["random_seed"]);inner_folds=int(cfg["validation"]["inner_folds"])
    summary=read_json(refined/"run.json")["summary"]
    refinement_policy=inputs["refinement_policy"]
    if family==summary["winner"]:
        path,metadata,contract=verified_previous_candidate(refined,summary)
        from lithiumscope.persistence.model_deserialization import load_model_artifact
        from lithiumscope.core.reproducibility.checkpoint_identity import _data_identity
        params=read_json(refined/"manifests/winner_final_params.json")
        fit=contract["manifest"]
        if (fit["params"]!=params or fit["predictors"]!=_data_identity(x) or fit["target"]!=_data_identity(y)
                or fit["groups"]!=_data_identity(groups) or fit["n_rows"]!=len(x)):
            raise ValueError("Previous fitted spectral component differs from current final TRAIN")
        bundle=load_model_artifact(path,model_group="model_2")
        if bundle["final_fit_contract"]["identity_sha256"]!=contract["identity_sha256"] or bundle["features"]!=list(x.columns):
            raise ValueError("Refined spectral artifact contract mismatch")
        inner=pd.read_csv(refined/"tables/winner_operating_development_oof.csv",dtype={"group":str})
        inner,frozen=verify_inner(inner,manifest,data,indices,[],data.threshold,inner_folds)
        if not np.isclose(frozen.selection.threshold,bundle["operating_threshold"],rtol=0,atol=1e-12):
            raise ValueError("Previous final operating threshold differs")
        print("  Se reutiliza el estimador espectral definitivo y su OOF interno verificado.",flush=True)
        return bundle["estimator"],params,metadata["calibration_policy"],frozen,inner,local,path
    # RF did not win the previous refinement. Only if selected here, finish
    # its existing bounded policy with one 12-trial final search (36 fits).
    opt=effective_optimization(cfg["optimization"],refinement_policy)
    params=optimize_winner(family,device,seed,x,y,groups,data.frame.Li_icpms.iloc[indices],
        local,opt,inner_folds,float(cfg["model"]["high_lithium_quantile"]),cfg["model"].get("fixed_threshold_ppm"),
        context.checkpoints/"final_spectral")
    mode,frozen,inner,evidence=choose_calibration(family,device,seed,params,x,y,groups,
        row_indices=indices,reserved_indices=[],inner_folds=inner_folds,objective="balanced_accuracy",
        row_context=local,policy=refinement_policy)
    write_json(context.manifests/"final_spectral_calibration.json",evidence)
    model=fit_policy(family,device,seed,params,x,y,groups,inner_folds,mode,row_context=local)
    return model,params,mode,frozen,inner,local,None


def persist_selected(context,refined,arm,cfg,data,manifest,device,inputs,policy,report,manifests):
    from lithiumscope.persistence.final_fit_contract import freeze_final_fit
    from lithiumscope.persistence.save_model import save_model_bundle
    from lithiumscope.model_2.preparation.patch_contract import make_patch_contract
    from lithiumscope.model_2.schema import feature_range_profile
    from lithiumscope.model_2.training.preprocessing.spectral_treatment import fitted_spectral_evidence
    from lithiumscope.model_2.training.preprocessing.population_treatment import fitted_population_evidence
    stage,family=arm.split("_",1)
    indices=np.flatnonzero(data.quality_mask)
    x=data.x.iloc[indices];y=data.y_full.iloc[indices];groups=data.groups.iloc[indices]
    spectral,params,mode,frozen,inner,local,previous=final_spectral(context,refined,family,cfg,data,manifest,device,inputs,indices)
    write_json(context.manifests/"winner_final_params.json",params)
    spectral_evidence=fitted_spectral_evidence(spectral,params["spectral_treatment"])
    write_json(context.manifests/"winner_spectral_treatment.json",{**spectral_evidence,"representation_name":spectral_name(params["spectral_treatment"])})
    write_json(context.manifests/"winner_population_treatment.json",fitted_population_evidence(spectral))
    if stage=="refined" and previous is not None:
        write_table(context.tables/"winner_operating_development_oof.csv",inner)
        return previous,{"reused_existing_candidate":True,"operating_threshold":float(frozen.selection.threshold),
                         "geographic_weight":0.,"spectral_treatment_name":spectral_name(params["spectral_treatment"])}
    estimator=spectral;probe=x;final_cut=float(frozen.selection.threshold);fusion_contract=None
    final_metrics=frozen.selection.metrics
    if stage=="hybrid":
        inner=geo_inner_oof(manifest,inner)
        fusion=learn_fusion(inner,indices,[],policy,inputs["refinement_policy"])
        geography=GeographicReference().fit(manifest.iloc[indices],y)
        estimator=SpectralGeographicEstimator(spectral,geography,list(x.columns),fusion)
        probe=append_coordinates(x,manifest.iloc[indices])
        final_cut=fusion.threshold
        final_metrics=fusion.evidence["calibrated_inner_metrics" if fusion.calibrator is not None else "raw_inner_metrics"]
        fusion_contract={"method":"nearest_eligible_train_haversine_equal_distance_ties",
            "coordinate_columns":list(COORDINATES),"weight":fusion.weight,"calibration":fusion.evidence["calibration"],
            "requires_verified_patch_coordinates":True,
            "inner_nearest_distance_q95_m":float(inner.nearest_train_m.quantile(.95)),
            "calibrator_parameters":None if fusion.calibrator is None else {
                "coefficient":float(fusion.calibrator.coef_[0,0]),"intercept":float(fusion.calibrator.intercept_[0])}}
        write_json(context.manifests/"final_fusion_policy.json",fusion.evidence)
        inner=inner.assign(fused_score=fusion.inner_scores)
    write_table(context.tables/"winner_operating_development_oof.csv",inner)
    fit_policy_record={"algorithm":family,"variant":arm,"li_cutoff_ppm":data.threshold,
        "operating_threshold":final_cut,"spectral_calibration":mode,"quality_policy":data.quality_audit,
        "row_context":local,"geographic_fusion":fusion_contract,"previous_refinement":inputs["refined"]["run_id"],
        "reused_spectral_artifact_sha256":file_sha256(previous) if previous else None}
    digest=manifests.dataset_manifest.source_sha256
    contract=freeze_final_fit(x=probe,y=y,groups=groups,
        row_ids=[stable_source_row_id(digest,int(i)) for i in indices],dataset_sha256=digest,
        training_signature=context.tracker.payload["summary"]["training_signature"],
        params=params,policy=fit_policy_record)
    patch=make_patch_contract(bands=cfg["imagery"]["bands"],pixels=cfg["imagery"].get("patch_pixels",32),
        size_m=cfg["imagery"].get("patch_size_m",640))
    shared={"algorithm":family,"variant_id":arm,"feature_extractor_version":4,
        "spectral_representation":"historical_126_plus_real_S2_rededge_44",
        "spectral_treatment":params["spectral_treatment"],"spectral_treatment_name":spectral_name(params["spectral_treatment"]),
        "population_treatment":params["population_treatment"],"calibration_policy":mode,
        "patch_input_contract":patch,"threshold_ppm":data.threshold,
        "target_quantile":float(cfg["model"]["high_lithium_quantile"]) if cfg["model"].get("fixed_threshold_ppm") is None else None,
        "operating_threshold":final_cut,"operating_threshold_objective":"balanced_accuracy",
        "operating_threshold_metrics":final_metrics,"operating_threshold_scope":"development_selection_not_external_evaluation",
        "experimental_only":True,"rededge_band_assets":["rededge1","rededge2","rededge3","nir08"],
        "geographic_fusion":fusion_contract}
    bundle={**shared,"estimator":estimator,"final_fit_contract":contract,"features":list(x.columns),
        "band_names":list(cfg["imagery"]["bands"]),"normalize_per_band":bool(cfg["imagery"].get("normalize_per_band",False)),
        "rededge_same_scene_required":True,"applicability_profile":feature_range_profile(x),
        "quality_min_joint_valid":float(cfg["quality_training"]["minimum_joint_valid_fraction"])}
    from lithiumscope.core.scientific.evaluation.classification_metrics import classification_metrics
    table=pd.read_csv(context.tables/f"oof_predictions_{arm}.csv")
    metadata={**shared,"label":get_label(family)+(" — espectral-geográfico" if stage=="hybrid" else " — refinado"),
        "model_group":"model_2","run_id":context.run_id,"run_kind":"final_evaluation",
        "samples":len(data.x),"training_samples_after_quality":len(x),"train_only_quality":data.quality_audit,
        "dataset_sha256":digest,"final_fit_contract_sha256":contract["identity_sha256"],
        "eligible_for_individual_release":False,"activation_forbidden":True,"real_rededge_same_scene_required":True,
        "model1_chemistry_used_as_m2_features":False,"provisional_georoc_sample_count":len(data.x)-min(len(data.x),706),
        "metrics":classification_metrics(table.y_true,table.prospectivity_score),
        "final_evaluation":report,"release_gate":{"pass":False,"reason":"no_independent_external_holdout"},
        "scope_note":"Development prospectivity ranking, not deposit probability."}
    recovered=recover_candidate(context.run_id,contract)
    path,_=recovered or save_model_bundle("model_2",arm,bundle,metadata,run_id=context.run_id,
        dataset_manifest_path=manifests.dataset_manifest_path,
        feature_schema={"features":list(x.columns),"coordinate_columns":list(COORDINATES) if fusion_contract else []},
        config_name="model_2",activate=False,verification_probe=probe.iloc[np.unique(np.linspace(0,len(probe)-1,min(32,len(probe)),dtype=int))],
        config_snapshot_path=context.config_snapshot/"model_2.yaml")
    return path,{"reused_existing_candidate":False,"operating_threshold":final_cut,
        "geographic_weight":fusion_contract["weight"] if fusion_contract else 0.,
        "spectral_treatment_name":spectral_name(params["spectral_treatment"])}
