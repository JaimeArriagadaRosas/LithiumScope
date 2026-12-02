"""Sequential M2 candidate intake; separate from frozen production and training."""
from __future__ import annotations

import io
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.eda_artifacts import new_run, complete_run, fail_run
from lithiumscope.results.atomic_exports import write_json, write_table
from .m2_source_catalog import local_sources
from .m2_intake import screen
from .m2_imagery_screen import bounded_screen
from .m2_figshare import la_negra_original, read_la_negra
from .m2_candidate_queue import consolidate
from .m2_public_intake import acquire_public

SARCHI = "https://doi.pangaea.de/10.1594/PANGAEA.954626?format=textfile"


def read_sarchi(path):
    """Read original PANGAEA metadata + TSV; no inferred method or accuracy."""
    content = Path(path).read_text(encoding="utf-8-sig")
    lines = content.splitlines()
    header = next((i for i,line in enumerate(lines) if line.startswith("Event\t") and "Li [µg/g]" in line), None)
    if header is None:
        raise ValueError("Unexpected PANGAEA table header")
    raw = pd.read_csv(io.StringIO("\n".join(lines[header:])),sep="\t")
    required={"Event","Comment","Latitude","Longitude","Li [µg/g]"}
    if not required <= set(raw) or raw.empty:
        raise ValueError("Incomplete PANGAEA data")
    raw["publication"]="10.1594/PANGAEA.954626"
    raw["surface_evidence"]="surface_sample_reported_not_verified_outcrop"
    return raw


def sarchi_original(directory):
    path=directory/"original.tsv"
    if path.is_file():
        return path
    with urlopen(Request(SARCHI,headers={"User-Agent":"LithiumScope-M2-EDA/1"}),timeout=15) as response:
        data=response.read(1_000_001)
    if len(data)>1_000_000:
        raise ValueError("PANGAEA payload exceeds research intake limit")
    directory.mkdir(parents=True,exist_ok=True)
    temporary=directory/"original.tsv.tmp"
    temporary.write_bytes(data)
    try:
        read_sarchi(temporary)
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()
    return path


def run_sources(source, *, canonical_state="complete"):
    root=RESULTS_DIR/"model_2"/"experiments"/"data_sources"
    directory=new_run(root/"profiles")
    tables=directory/"tables"
    records, profiles, hashes = [], [], {}
    cfg=load_config("model_2")
    try:
        # Candidate intake always compares to the frozen historical cohort, not a shifted population.
        history=PROJECT_ROOT/cfg["training"]["manifest_path"]
        if not history.is_file() or file_sha256(history)!=cfg["training"]["frozen_manifest_sha256"]:
            raise ValueError("Frozen historical manifest unavailable or changed")
        historical=pd.read_csv(history)
        hashes[str(history)]=file_sha256(history)
        items=local_sources()
        print(f"\n[2] Inventario y cribado de {len(items)} fuentes candidatas M2",flush=True)
        for i,(key,url,note,path) in enumerate(items,1):
            print(f"  [{i}/{len(items)}] {key}",flush=True)
            record={"source":key,"reference":url,"note":note,"approved_rows":0}
            try:
                if key=="sarchi_puna_2023" and not path.is_file():
                    path=sarchi_original(path.parent)
                    raw=read_sarchi(path)
                elif key=="la_negra_2026" and not path.is_file():
                    path=la_negra_original(path.parent)
                    raw=read_la_negra(path)
                elif key in ("gard_whole_rock_2019","mcgee_carran_2025") and not path.is_file():
                    path,raw,originals=acquire_public(key,path.parent,historical)
                    hashes.update({str(original):file_sha256(original) for original in originals})
                elif path is None or not path.is_file():
                    raise FileNotFoundError("Original/normalised intake unavailable; see reference and required schema")
                else:
                    raw=pd.read_csv(path,low_memory=False)
                digest=file_sha256(path)
                hashes[str(path)]=digest
                if key=="georoc_77" and path.name=="valid_new_samples.csv":
                    if raw.sample_id.astype(str).isin(historical.sample_id.astype(str)).any():
                        raise ValueError("Recovery ledger overlaps historical identifiers")
                    from lithiumscope.datasets.management.sources.model_2_paths import inspect_image_links
                    record["recovered_ledger_rows"]=len(raw)
                    record["image_links"]=inspect_image_links(raw.image_path,root=PROJECT_ROOT,verify_hash=True)
                    record["existing_patch_quality_verified"]=False
                    record["existing_patch_quality_reason"]="Recovered ledger only; requires complete v4 and QA evidence"
                if key=="georoc_77" and path.name!="valid_new_samples.csv":
                    n=len(historical)
                    if len(raw)<n or not raw.iloc[:n][["sample_id","Li_icpms","spatial_group"]].reset_index(drop=True).equals(
                            historical[["sample_id","Li_icpms","spatial_group"]].reset_index(drop=True)):
                        raise ValueError("Expanded source does not preserve historical prefix")
                    # Existing 783-patch inventory can verify QA of the 77 separately without enabling training.
                    from copy import deepcopy
                    from lithiumscope.model_2.eda.quality import patch_quality
                    from lithiumscope.model_2.preparation.features.v4_inputs import verify_spectral_v4_source
                    expanded_cfg=deepcopy(cfg)
                    expanded_cfg["training"]["expansion"]["enabled"]=True
                    try:
                        verify_spectral_v4_source(path,expanded_cfg)
                        qa,audit=patch_quality(path,expanded_cfg,raw)
                        write_table(tables/"georoc_77_verified_patch_quality.csv",qa.iloc[n:])
                        record["existing_patch_quality_verified"]=True
                        record["existing_patch_quality_rows"]=len(qa.iloc[n:])
                    except (OSError,ValueError,KeyError,RuntimeError) as exc:
                        record["existing_patch_quality_verified"]=False
                        record["existing_patch_quality_reason"]=str(exc)
                    raw=raw.iloc[n:].reset_index(drop=True)
                profile=screen(raw,historical,source_key=key)
                if file_sha256(path)!=digest:
                    raise ValueError("Original changed during source profile")
                profiles.append(profile)
                write_table(tables/f"{key}_site_screen.csv",profile)
                record.update(state="complete",rows=len(profile),potential_image_sites=int(profile.potential_image_site.sum()),
                              profile_scope="derived_M1_subset" if "verified M1 derived profile" in note else "available_source_table",
                              source_sha256=digest,source_path=str(path),
                              statuses={str(k):int(v) for k,v in profile.status.value_counts().items()})
            except (OSError,ValueError,KeyError,RuntimeError,TypeError) as exc:
                record.update(state="missing" if isinstance(exc,FileNotFoundError) else "blocked",reason=str(exc))
            records.append(record)
            print(f"    {record['state'].upper()} | filas={record.get('rows','N/D')} | sitios candidatos={record.get('potential_image_sites','N/D')} | admitidos=0",flush=True)
        all_rows=pd.concat(profiles,ignore_index=True) if profiles else pd.DataFrame()
        all_rows,duplicates=consolidate(all_rows)
        write_table(tables/"cross_source_near_site_review.csv",duplicates)
        print("\n[3] Consulta acotada Sentinel-2 L2A (máximo 16 celdas y 8 pilotos)",flush=True)
        imagery=bounded_screen(all_rows,cfg,root/"scene_metadata",pilot_root=root/"patch_pilots")
        write_table(tables/"candidate_scene_screen.csv",imagery)
        if not all_rows.empty:
            write_table(tables/"candidate_sites.csv",all_rows)
        if any(file_sha256(Path(p))!=digest for p,digest in hashes.items()):
            raise ValueError("Source originals changed during M2 source EDA")
        if imagery.state.eq("metadata_unavailable").any():
            records.append({"source":"sentinel2_provider","state":"partial","approved_rows":0,
                "reason":"One or more scene metadata requests failed; see candidate_scene_screen.csv"})
        if "patch_quality_verified" in imagery and "patch_qa_pass" in imagery and not imagery.patch_quality_verified.eq(True).all():
            # An unattempted site is not a negative result; the bounded pilot is not exhaustive.
            print("Pilotos acotados; no se certifican los sitios sin lectura real.",flush=True)
        comparison=pd.DataFrame([{k:v for k,v in row.items() if k!="statuses"} for row in records])
        write_table(tables/"source_inventory.csv",comparison)
        details={"model_group":"model_2","scope":"candidate_source_diagnostics","source_inventory":records,
                 "canonical_state":canonical_state,"all_sources_profiled":all(r["state"]=="complete" for r in records if r["source"]!="sentinel2_provider"),
                 "scene_checks":len(imagery),"scene_assets_available":int(imagery.state.eq("scene_assets_available").sum()),
                 "research_patch_pilots_verified":int(imagery.get("patch_quality_verified",pd.Series(dtype=bool)).eq(True).sum()),
                 "production_patches_downloaded":0,"new_labels_admitted":0,"model_fits":0,
                 "full_patch_qa_required":True,"source_hashes":hashes}
        key=canonical_json_hash({"hashes":hashes,"records":records,"imagery":imagery.fillna("").to_dict("records"),
                                 "revision":"m2_intake_v2"})
        complete_run(directory,signature_value=key,details=details)
        print(f"[OK] Evidencia de fuentes M2: {directory}",flush=True)
        return records, [], directory/"manifest.json"
    except Exception as exc:
        fail_run(directory,exc)
        print(f"[BLOQUEADO] Fuentes M2: {exc}",flush=True)
        return [{"source":"m2_source_inventory","state":"blocked","reason":str(exc),"approved_rows":0}],[],directory/"failure.json"
