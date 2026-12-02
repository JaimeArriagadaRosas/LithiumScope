"""Interactive 5 > 2 > 2: source decisions, real patches, reusable matrix; zero model fits."""
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_table,write_json
from lithiumscope.model_2.preparation.features.v4_inputs import load_spectral_v4_training_frame
from lithiumscope.model_2.eda.quality import patch_quality
from lithiumscope.model_2.data.sample_source import _spatial_group
from lithiumscope.tools.acquisition.sentinel2.provider import Sentinel2Provider
from lithiumscope.model_2.preparation.sources.m2_imagery_screen import diagnostic_config
from .evidence import BASE,inputs,key_for,require_ready,seal,relative,read_json,workspace_path
from .selection import original_rows,select_sites
from .imagery import acquire_site,archive_patch


def run(source,*,cfg=None):
    source=Path(source)
    cfg=load_config("model_2") if cfg is None else cfg
    print("\nPREPARACIÓN Y TRATAMIENTO | MODELO 2",flush=True)
    try:
        ready=require_ready(source,cfg)
        record=read_json(ready/"manifest.json")
        print(f"[OK] Datos M2 ya tratados: {record['rows']} observaciones",flush=True)
        return "complete",{"prepared_path":str(ready),"prepared_manifest":record,"reused":True}
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(f"    Preparando datos: {exc}",flush=True)
    print("[1/6] Verificación EDA e inventario de fuentes",flush=True)
    canonical,inventory=inputs(source,cfg)
    key=key_for(source,cfg,canonical,inventory)
    directory=BASE/f"preparation_{datetime.now(timezone.utc):%Y%m%dT%H%M%S_%fZ}_{uuid4().hex[:8]}"
    directory.mkdir(parents=True,exist_ok=False)
    historical=pd.read_csv(source)
    frame=load_spectral_v4_training_frame(source,cfg)
    quality,_=patch_quality(source,cfg,historical)
    features=list(frame.columns[2:])
    if len(features)!=170 or list(frame.columns[:2])!=["Li_icpms","spatial_group"]:
        raise ValueError("Unexpected V4 schema")
    quality=quality.copy()
    original_eligible=int(quality.train_eligible.sum())
    quality["patch_receipt"]=""
    quality["source_cohort"]="historical"
    source_table=pd.read_csv(inventory/"tables/candidate_sites.csv",low_memory=False,dtype={"source_unique_id":str})
    print("[2/6] Diagnóstico preventivo de población, identidad, dominio y procedencia",flush=True)
    from .balance import write_population
    historical_balance=write_population(directory,historical,quality,"before_acquisition")
    review,upstream=original_rows(inventory,source_table.loc[source_table.pilot_review_eligible & source_table.source_key.isin(
        ["georoc_andean_202609","georoc_felsic_rocks"])])
    if review.empty:
        review=pd.DataFrame(columns=["source_key","source_row","source_unique_id","provisional_development_eligible"])
    queue=select_sites(source_table,review,historical,cfg,quality)
    write_table(directory/"source_provenance.csv",review)
    write_table(directory/"candidate_queue.csv",queue)
    from lithiumscope.model_2.preparation.sources.m2_public_intake import gard_subset,acquire,GARD_RECORD,GARD_FILES
    from lithiumscope.core.paths import PROJECT_ROOT
    gard=PROJECT_ROOT/"data/raw/model_2/research/gard_whole_rock_2019"
    decisions={"georoc_77":"not_located_no_reconstruction","mcgee_carran_2025":"deferred_transfer_and_linkage",
        "la_negra_2026":"excluded_partial_digest","sarchi_puna_2023":"deferred_geographic_transfer",
        "macusani_2025":"excluded_concentration_transfer","gard_whole_rock_2019":"local_schema_review_only"}
    try:
        sample,trace=gard/"sample.csv",gard/"trace.csv"
        if not sample.is_file() or not trace.is_file():
            raise FileNotFoundError("Gard originals unavailable; no repeated download")
        for original in (sample,trace):
            md5,limit=GARD_FILES[original.name]
            acquire(GARD_RECORD+original.name+"?download=1",original,limit,md5)
        subset=gard_subset(sample,trace,historical)
        write_table(directory/"gard_regional_review.csv",subset)
        decisions["gard_rows_review_only"]=len(subset)
        upstream.update({relative(p):file_sha256(p) for p in (sample,trace)})
    except (OSError,ValueError,KeyError,TypeError) as exc:
        decisions["gard_reason"]=str(exc)
    write_json(directory/"source_decisions.json",decisions)
    print("[3/6] Recuperación de imágenes históricas deficientes",flush=True)
    provider=Sentinel2Provider(diagnostic_config(cfg))
    from lithiumscope.core.paths import RESULTS_DIR
    cache=RESULTS_DIR/"model_2"/"experiments/data_sources"
    manifest=historical.copy()
    audit=[]
    # Historical observations remain exact same labels, positions and folds.
    # Alternate images replace only in this prepared copy, never in originals.
    for number,(image,part) in enumerate(quality.loc[~quality.train_eligible].groupby("image_sha256"),1):
        idx=part.index
        first=historical.loc[idx[0]]
        row={"image_sha256":str(image),"rows":len(idx),"state":"unrecovered"}
        try:
            if historical.loc[idx,["latitude","longitude"]].drop_duplicates().shape[0]!=1:
                raise ValueError("Historical image maps to multiple coordinates")
            feat,raw,receipt,path,scene=acquire_site(first.latitude,first.longitude,cfg,cache,provider,excluded_scene=first.sentinel_scene_id)
            if list(feat)!=features:
                raise ValueError("V4 feature order mismatch")
            token="recovered_"+str(image)[:20]
            image_path,qa_path=archive_patch(directory,token,raw,path)
            frame.loc[idx,features]=list(feat.values())
            manifest.loc[idx,"image_path"]=image_path
            manifest.loc[idx,"sentinel_scene_id"]=scene["id"]
            manifest.loc[idx,"sentinel_cloud_cover"]=scene["properties"]["eo:cloud_cover"]
            if "sentinel_datetime" in manifest:
                manifest.loc[idx,"sentinel_datetime"]=scene["properties"].get("datetime","")
            quality.loc[idx,"train_eligible"]=True
            quality.loc[idx,"image_sha256"]=file_sha256(workspace_path(image_path))
            quality.loc[idx,"sixband_joint_valid_fraction"]=float(np.isfinite(raw[:6]).all(axis=0).mean())
            quality.loc[idx,"rededge_joint_valid_fraction"]=float(np.isfinite(raw[6:]).all(axis=0).mean())
            quality.loc[idx,"minimum_band_valid_fraction"]=float(np.isfinite(raw).mean(axis=(1,2)).min())
            quality.loc[idx,"center_joint_valid_fraction"]=float(np.isfinite(raw).all(axis=0)[8:24,8:24].mean())
            quality.loc[idx,"patch_receipt"]=qa_path
            row.update(state="recovered",scene=scene["id"],patch_receipt=qa_path)
        except (OSError,ValueError,KeyError,TypeError,RuntimeError) as exc:
            row["reason"]=str(exc)
        audit.append(row)
        print(f"  Histórico {number}: {row['state']} ({len(idx)} filas)",flush=True)
    write_table(directory/"historical_recovery.csv",pd.DataFrame(audit,columns=["image_sha256","rows","state","scene","patch_receipt","reason"]))
    print("[4/6] Adquisición real de sitios provisionales seleccionados",flush=True)
    extra_manifest,extra_frame,extra_quality,attempts=[],[],[],[]
    chosen=queue.loc[queue.selected].sort_values("priority_rank") if "selected" in queue else queue.iloc[:0]
    for i,row in enumerate(chosen.itertuples(),1):
        result={"source_key":row.source_key,"source_row":int(row.source_row),"cluster":int(row.cluster),"state":"rejected"}
        try:
            feat,raw,receipt,path,scene=acquire_site(row.latitude,row.longitude,cfg,cache,provider)
            if list(feat)!=features:
                raise ValueError("V4 feature order mismatch")
            token="M2_GEOROC_"+str(row.source_unique_id).replace(".","_")
            if not token.removeprefix("M2_GEOROC_").replace("_","").isalnum():
                raise ValueError("Invalid source identity")
            group=_spatial_group(row.latitude,row.longitude,float(cfg["training"]["spatial_group_degrees"]))
            image_path,qa_path=archive_patch(directory,token,raw,path)
            extra_manifest.append({"sample_id":token,"Li_icpms":row.li_ppm,"latitude":row.latitude,"longitude":row.longitude,
                "spatial_group":group,"image_path":image_path,"sentinel_scene_id":scene["id"],
                "sentinel_cloud_cover":scene["properties"]["eo:cloud_cover"],"sentinel_datetime":scene["properties"].get("datetime",""),
                "source_dataset":"GEOROC_provisional","source_citation":row.source_publication,
                "source_unique_id":row.source_unique_id,"coordinate_verification":"reported_precision_not_accuracy",
                "field_certified":False})
            extra_frame.append({"Li_icpms":row.li_ppm,"spatial_group":group,**feat})
            extra_quality.append({"sample_id":token,"image_sha256":file_sha256(workspace_path(image_path)),
                "sixband_joint_valid_fraction":float(np.isfinite(raw[:6]).all(axis=0).mean()),
                "rededge_joint_valid_fraction":float(np.isfinite(raw[6:]).all(axis=0).mean()),
                "minimum_band_valid_fraction":float(np.isfinite(raw).mean(axis=(1,2)).min()),
                "center_joint_valid_fraction":float(np.isfinite(raw).all(axis=0)[8:24,8:24].mean()),
                "train_eligible":True,"source_cohort":"GEOROC_provisional","patch_receipt":qa_path})
            result.update(state="provisional_development_ready",sample_id=token,patch_receipt=qa_path)
        except (OSError,ValueError,KeyError,TypeError,RuntimeError) as exc:
            result["reason"]=str(exc)
        attempts.append(result)
        print(f"  [{i}/{len(chosen)}] {row.source_key}: {result['state']}",flush=True)
    write_table(directory/"acquisition_review.csv",pd.DataFrame(attempts,columns=["source_key","source_row","cluster","state","sample_id","patch_receipt","reason"]))
    if extra_manifest:
        manifest=pd.concat([manifest,pd.DataFrame(extra_manifest)],ignore_index=True)
        frame=pd.concat([frame,pd.DataFrame(extra_frame)],ignore_index=True)
        quality=pd.concat([quality,pd.DataFrame(extra_quality)],ignore_index=True)
    prepared_balance=write_population(directory,manifest,quality,"after_acquisition")
    print("[5/6] Tratamientos preventivos de población y representación (sin clasificador)",flush=True)
    from .treatments import treatment_tables
    treatment_tables(directory,manifest,frame,quality,cfg)
    print("[6/6] Sellado y preflight espacial; cero ajustes",flush=True)
    write_table(directory/"prepared_manifest.csv",manifest)
    write_table(directory/"training_v4_170.csv",frame)
    write_table(directory/"quality.csv",quality)
    from .treatments import validate_partitions,write_fold_treatments
    folds=validate_partitions(directory,manifest,frame,quality,cfg)
    plans=write_fold_treatments(directory,manifest,frame,quality,cfg,folds)
    from .preventive import prepare_alternatives
    alternatives=prepare_alternatives(directory,frame,plans,cfg)
    print(f"  Alternativas TRAIN: {alternatives['complete']} listas | {alternatives['blocked']} no factibles",flush=True)
    for run in (canonical,inventory):
        upstream[relative(run/"manifest.json")]=file_sha256(run/"manifest.json")
        for name,digest in read_json(run/"manifest.json")["artifacts"].items():
            upstream[relative(run/name)]=digest
    for path,digest in read_json(inventory/"manifest.json")["source_hashes"].items():
        upstream[relative(workspace_path(path))]=digest
    from lithiumscope.model_2.preparation.features.v4_inputs import spectral_v4_paths
    for path in spectral_v4_paths(source,cfg):
        upstream[relative(path)]=file_sha256(path)
    qa_inventory=PROJECT_ROOT/cfg["quality_training"]["inventory_path"]
    upstream[relative(qa_inventory)]=file_sha256(qa_inventory)
    anchor=PROJECT_ROOT/cfg["validation"]["anchor_legacy"]["folds_file"]
    upstream[relative(anchor)]=file_sha256(anchor)
    from lithiumscope.results.organization.thematic_exports import export_thematic
    export_thematic(directory/"exports", sorted(directory.glob("*.csv")), scope="preparation", strict=False)
    record=seal(directory,source,cfg,key,{"rows":len(frame),"historical_rows":len(historical),
        "new_provisional_rows":len(extra_manifest),"new_field_certified_rows":0,
        "selected_sites":len(chosen),"recovered_historical_rows":int(quality.iloc[:len(historical)].train_eligible.sum())-original_eligible,
        "expansion_state":"provisional_rows_prepared" if extra_manifest else "historical_only_no_accepted_new_sites",
        "selected_patch_failures":len(chosen)-len(extra_manifest),
        "training_eligible":int(quality.train_eligible.sum()),"features":features,"model_fits":0,
        "population_before":historical_balance,"population_after":prepared_balance,
        "preventive_treatments":alternatives,
        "release_eligible":False,"scope":"development_only_provisional_sources","eda_path":relative(canonical),
        "source_inventory_path":relative(inventory)},upstream)
    print(f"[OK] Preparación lista: {len(frame)} filas | nuevas provisionales={len(extra_manifest)} | QA={record['training_eligible']} | {directory}",flush=True)
    return "complete",{"prepared_path":str(directory),"prepared_manifest":record,"reused":False}


def ensure_training_data(source,cfg):
    """One entry point for training: reuse actual treated data or prepare them now."""
    state,record=run(source,cfg=cfg)
    if state!="complete":
        raise RuntimeError("No fue posible preparar los datos de entrenamiento M2")
    return Path(record["prepared_path"])
