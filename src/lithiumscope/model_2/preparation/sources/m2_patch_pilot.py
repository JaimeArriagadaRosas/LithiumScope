"""Read a bounded real optical patch; archive QA evidence separately from all model inputs."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json

BANDS=("red","green","blue","nir","swir16","swir22","rededge1","rededge2","rededge3","nir08")


def inspect_patch(scene,latitude,longitude,root,*,reader=None):
    from lithiumscope.model_2.methodology.spectral.satellite_quality import analyze_arrays, scene_metadata
    from lithiumscope.tools.acquisition.sentinel2.provider import _asset_href,_read_patch

    reader=reader or _read_patch
    try:
        radiometry=scene_metadata(scene,BANDS)
        identity={"scene_id":scene["id"],"latitude":float(latitude),"longitude":float(longitude),
                  "bands":list(BANDS),"radiometry":radiometry,"scl_asset":_asset_href(scene,"scl"),
                  "patch_size_m":640,"patch_pixels":32,"qa_revision":"ten_band_scl_v1"}
        key=canonical_json_hash(identity)
        directory=Path(root)/key
        archive=directory/"pixels.npz"
        receipt=directory/"qa.json"
        if archive.is_file() and receipt.is_file():
            record=json.loads(receipt.read_text(encoding="utf-8"))
            if record.get("identity")==identity and record.get("pixels_sha256")==file_sha256(archive):
                return {**record["summary"],"patch_evidence":str(receipt)}
        arrays=np.stack([reader(_asset_href(scene,band),latitude,longitude,640,32) for band in BANDS])
        scl=reader(_asset_href(scene,"scl"),latitude,longitude,640,32,categorical=True)
        if arrays.shape!=(10,32,32) or scl.shape!=(32,32):
            raise ValueError("Unexpected patch dimensions")
        qa=analyze_arrays(arrays[:6],scl)
        joint=float(np.isfinite(arrays).all(axis=0).mean())
        rededge=float(np.isfinite(arrays[6:]).all(axis=0).mean())
        accepted=bool(qa["scientifically_accepted_proxy"] and joint>=.95 and rededge>=.95)
        summary={"patch_quality_verified":True,"patch_qa_pass":accepted,
                 "patch_scene_id":str(scene["id"]),"ten_band_joint_valid":joint,
                 "rededge_joint_valid":rededge,"scl_blocked_fraction":qa["local_scl_blocked_fraction"],
                 "scl_nonvegetated_fraction":qa["scl_class5_not_vegetated_fraction"],
                 "field_rock_exposure_certified":False}
        directory.mkdir(parents=True,exist_ok=True)
        # Audit-only arrays are never training patches. Keep DN and SCL, plus radiometry in receipt.
        temporary=directory/"pixels.tmp.npz"
        np.savez_compressed(temporary,raw_dn=arrays,scl=scl)
        temporary.replace(archive)
        write_json(receipt,{"identity":identity,"pixels_sha256":file_sha256(archive),
                            "summary":summary,"six_band_qa":qa})
        return {**summary,"patch_evidence":str(receipt)}
    except (OSError,ValueError,RuntimeError,TypeError,KeyError,ImportError) as exc:
        return {"patch_quality_verified":False,"patch_qa_pass":False,
                "patch_reason":str(exc),"field_rock_exposure_certified":False}
