"""Acquire and extract the canonical V4 representation from verified real patch receipts."""
from pathlib import Path
import shutil
import json

import numpy as np
from lithiumscope.core.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.experiments.data_lab.source_studies.m2_imagery_screen import check_scene
from lithiumscope.experiments.data_lab.source_studies.m2_patch_pilot import BANDS,inspect_patch
from lithiumscope.model_2.preparation.image_preprocessing import preprocess_image
from lithiumscope.model_2.preparation.features.spectral import extract_spectral_features
from lithiumscope.model_2.preparation.features.rededge import reflectance_from_dn,extract_rededge_v4,append_rededge_features
from .evidence import relative


def extract(receipt_path):
    path=Path(receipt_path)
    receipt=json.loads(path.read_text(encoding="utf-8"))
    archive=path.parent/"pixels.npz"
    if not receipt["summary"]["patch_qa_pass"] or file_sha256(archive)!=receipt["pixels_sha256"]:
        raise ValueError("Patch receipt failed quality or integrity")
    identity=receipt["identity"]
    if identity["bands"]!=list(BANDS) or identity["patch_pixels"]!=32 or identity["patch_size_m"]!=640:
        raise ValueError("Patch geometry or band contract changed")
    with np.load(archive,allow_pickle=False) as data:
        raw=data["raw_dn"]
        scl=data["scl"]
    from lithiumscope.model_2.methodology.spectral.satellite_quality import analyze_arrays
    qa=analyze_arrays(raw[:6],scl)
    if raw.shape!=(10,32,32) or not qa["scientifically_accepted_proxy"] or np.isfinite(raw).all(axis=0).mean()<.95:
        raise ValueError("Actual patch failed ten-band/SCL QA")
    scales=tuple((identity["radiometry"][b]["scale"],identity["radiometry"][b]["offset"]) for b in BANDS[6:])
    base=extract_spectral_features(preprocess_image(raw[:6],normalize_per_band=False))
    red,_=extract_rededge_v4(reflectance_from_dn(raw[6:],scales),min_joint_valid=.95)
    return append_rededge_features(base,red),raw,receipt


def acquire_site(lat,lon,cfg,cache,provider,*,excluded_scene=None):
    from lithiumscope.experiments.data_lab.source_studies.m2_imagery_screen import diagnostic_config,ASSETS
    # Use cached pilot scene search for expansion. Recovery searches alternate scenes.
    if excluded_scene:
        options=provider.search_candidate_scenes(lat,lon,datetime=diagnostic_config(cfg).datetime,max_items=20)
        scenes=[s for s in options if s.get("id")!=excluded_scene and ASSETS<=set(s.get("assets",{}))][:4]
    else:
        result=check_scene(lat,lon,cfg,cache/"scene_metadata",provider=provider)
        scenes=result.get("pilot_scenes",[])
        if not scenes:
            raise ValueError(result.get("reason") or result["state"])
    errors=[]
    for scene in scenes:
        result=inspect_patch(scene,lat,lon,cache/"patch_pilots")
        if result.get("patch_qa_pass"):
            features,raw,receipt=extract(result["patch_evidence"])
            return features,raw,receipt,Path(result["patch_evidence"]),scene
        errors.append(str(result.get("patch_reason") or "local QA rejected"))
    raise ValueError("; ".join(errors) or "No alternative compatible scene")


def archive_patch(directory,sample_id,raw,receipt_path):
    dest=directory/"patches"/sample_id
    dest.mkdir(parents=True,exist_ok=True)
    for name in ("qa.json","pixels.npz"):
        shutil.copy2(receipt_path.parent/name,dest/name)
    np.save(dest/"six_bands.npy",raw[:6])
    return relative(dest/"six_bands.npy"),relative(dest/"qa.json")
