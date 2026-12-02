"""Read immutable local evidence and publish/verify a reusable preparation bundle."""
from pathlib import Path
import json

from lithiumscope.results.organization.run_paths import eda_directories, canonical_eda_reference
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.eda_artifacts import verify_eda
from lithiumscope.results.atomic_exports import write_json
from .treatment_paths import physical_inventory

import numpy as np
import pandas as pd

BASE=RESULTS_DIR/"model_2"/"data_preparation"/"targeted"
REVISION="m2_targeted_v2"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def workspace_path(value):
    path=Path(value)
    if not path.is_absolute():
        path=PROJECT_ROOT/path
    if not path.resolve().is_relative_to(PROJECT_ROOT.resolve()):
        raise ValueError(f"Evidence outside workspace: {value}")
    relative_name = path.relative_to(PROJECT_ROOT).as_posix()
    canonical = PROJECT_ROOT / canonical_eda_reference(relative_name)
    return canonical if canonical.parent.is_dir() or canonical.exists() else path


def relative(path):
    return Path(path).resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()


def preparation_config(cfg,*,include_policy=True):
    """Only data/partition settings, never algorithm or optimization settings."""
    from copy import deepcopy
    training=deepcopy(cfg["training"])
    if not include_policy:
        training.pop("targeted_preparation",None)
    return {"training":training,"imagery":cfg["imagery"],"quality_training":cfg["quality_training"],
        "validation":cfg["validation"],"model":{k:cfg["model"].get(k) for k in
        ("target_mode","high_lithium_quantile","fixed_threshold_ppm","random_seed")}}


def inputs(source,cfg,*,refresh=True):
    digest=file_sha256(source)
    if digest!=cfg["training"]["frozen_manifest_sha256"]:
        raise ValueError("Frozen historical source changed")
    canonical=None
    inventory=None
    for path in reversed(eda_directories(RESULTS_DIR, "model_2")):
        try:
            rec=read_json(path/"manifest.json")
            previous=preparation_config(rec["effective_config"],include_policy=False)
            current=preparation_config(cfg,include_policy=False)
            if (rec.get("source_sha256")==digest and rec.get("eda_revision")=="m2_integral_v1"
                    and previous==current and verify_eda(path,rec["signature"])):
                canonical=path
                break
        except (OSError,ValueError,KeyError,TypeError):
            continue
    for path in sorted((RESULTS_DIR/"model_2"/"experiments/data_sources/profiles").glob("eda_*"),reverse=True):
        try:
            rec=read_json(path/"manifest.json")
            if (rec.get("scope")=="candidate_source_diagnostics" and rec.get("canonical_state")=="complete"
                    and "tables/candidate_sites.csv" in rec["artifacts"]
                    and "tables/cross_source_near_site_review.csv" in rec["artifacts"]
                    and verify_eda(path,rec["signature"])):
                # Recheck every actual source table; do not use a stale derived inventory.
                if any(file_sha256(workspace_path(p))!=v for p,v in rec["source_hashes"].items()):
                    continue
                if digest not in rec["source_hashes"].values():
                    continue
                inventory=path
                break
        except (OSError,ValueError,KeyError,TypeError):
            continue
    if refresh and (canonical is None or inventory is None):
        if canonical is None:
            print("    Generando análisis exploratorio histórico necesario...",flush=True)
            from lithiumscope.model_2.eda.pipeline import run_eda
            run_eda(source,config=cfg)
        if inventory is None:
            print("    Generando inventario de fuentes necesario...",flush=True)
            from lithiumscope.model_2.preparation.sources.m2_sources import run_sources
            run_sources(source,canonical_state="complete")
        return inputs(source,cfg,refresh=False)
    if canonical is None or inventory is None:
        raise FileNotFoundError("No fue posible obtener las evidencias de datos M2; consulte el diagnóstico de fuentes")
    return canonical,inventory


def code_identity():
    from importlib.metadata import version
    # Bind the preparation implementation and the exact image extraction contract.
    from lithiumscope.model_2.preparation.features import spectral,rededge
    from lithiumscope.model_2.preparation import image_preprocessing
    from lithiumscope.model_2.preparation.sources import m2_imagery_screen,m2_patch_pilot,m2_public_intake
    files=[*Path(__file__).parent.glob("*.py"),*[Path(x.__file__) for x in (
        spectral,rededge,image_preprocessing,m2_imagery_screen,m2_patch_pilot,m2_public_intake)]]
    return canonical_json_hash({"code":{p.name:file_sha256(p) for p in sorted(files)},
        "versions":{n:version(n) for n in ("numpy","pandas","scikit-learn","rasterio")}})


def key_for(source,cfg,canonical,inventory):
    return canonical_json_hash({"revision":REVISION,"config":preparation_config(cfg),"source":file_sha256(source),
        "canonical":file_sha256(canonical/"manifest.json"),"inventory":file_sha256(inventory/"manifest.json"),
        "implementation":code_identity()})


def verify_bundle(directory,source,cfg,*,expected_key=None):
    directory=Path(directory)
    if not directory.resolve().is_relative_to(BASE.resolve()) or directory.is_symlink():
        raise ValueError("Unregistered prepared M2 bundle")
    rec=read_json(directory/"manifest.json")
    if (rec.get("state")!="complete" or rec.get("revision")!=REVISION or
            rec.get("source_sha256")!=file_sha256(source) or rec.get("config_sha256")!=canonical_json_hash(preparation_config(cfg))
            or rec.get("code_identity")!=code_identity() or
            (expected_key is not None and rec.get("key")!=expected_key)):
        raise ValueError("Los datos tratados requieren actualización")
    actual={p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file() and p!=directory/"manifest.json"}
    paths = physical_inventory(directory, rec["artifacts"])
    if actual!={p.relative_to(directory.resolve()).as_posix() for p in paths.values()}:
        raise ValueError("M2 prepared artifact inventory differs")
    for name,digest in rec["artifacts"].items():
        path=paths[name]
        if path.is_symlink() or not path.resolve().is_relative_to(directory.resolve()) or file_sha256(path)!=digest:
            raise ValueError(f"M2 prepared artifact changed: {name}")
    for name,digest in rec["upstream_hashes"].items():
        path = workspace_path(name)
        if not path.is_file() and path.suffix == ".csv" and (path.parent.parent / "table_catalog.json").is_file():
            from hashlib import sha256
            from lithiumscope.results.organization.eda_tables import logical_csv_bytes
            actual = sha256(logical_csv_bytes(path)).hexdigest()
        else:
            actual = file_sha256(path)
        if actual != digest:
            raise ValueError(f"M2 prepared upstream changed: {name}")
    source_frame=pd.read_csv(source)
    manifest=pd.read_csv(directory/"prepared_manifest.csv")
    frame=pd.read_csv(directory/"training_v4_170.csv")
    qa=pd.read_csv(directory/"quality.csv")
    n=len(source_frame)
    if (len(manifest)!=len(frame) or len(frame)!=len(qa) or len(manifest)!=rec["rows"]
            or manifest.sample_id.duplicated().any() or list(manifest.sample_id)!=list(qa.sample_id)
            or list(frame.columns)!=["Li_icpms","spatial_group",*rec["features"]]
            or len(rec["features"])!=170 or not np.isfinite(frame[rec["features"]].to_numpy(float)).all()
            or not np.array_equal(frame.Li_icpms,manifest.Li_icpms)
            or list(frame.spatial_group)!=list(manifest.spatial_group)
            or not manifest.iloc[:n][["sample_id","Li_icpms","spatial_group","latitude","longitude"]].reset_index(drop=True).equals(
                source_frame[["sample_id","Li_icpms","spatial_group","latitude","longitude"]].reset_index(drop=True))
            or not qa.train_eligible.isin([True,False]).all()):
        raise ValueError("M2 prepared sample/feature/QA alignment failed")
    # The prepared source must not silently reference missing historical or newly archived images.
    from lithiumscope.datasets.management.sources.model_2_paths import resolve_image_path
    for row,patch in zip(manifest.itertuples(),qa.itertuples(),strict=True):
        path=resolve_image_path(row.image_path)
        if file_sha256(path)!=patch.image_sha256:
            raise ValueError(f"Prepared image identity changed: {row.sample_id}")
    return rec,frame,qa


def require_ready(source,cfg):
    pointer=BASE/"latest.json"
    if not pointer.is_file():
        raise FileNotFoundError("Datos M2 todavía no preparados")
    record=read_json(pointer)
    name=record["directory"]
    if Path(name).name!=name or not name.startswith("preparation_"):
        raise ValueError("Invalid M2 preparation pointer")
    directory=BASE/name
    if file_sha256(directory/"manifest.json")!=record["manifest_sha256"]:
        raise ValueError("M2 preparation pointer integrity mismatch")
    verify_bundle(directory,source,cfg,expected_key=record["key"])
    return directory


def seal(directory,source,cfg,key,details,upstream):
    artifacts={p.relative_to(directory).as_posix():file_sha256(p)
        for p in sorted(directory.rglob("*")) if p.is_file() and p.name!="manifest.json"}
    record={"state":"complete","revision":REVISION,"key":key,"source_sha256":file_sha256(source),
        "config_sha256":canonical_json_hash(preparation_config(cfg)),"code_identity":code_identity(),"artifacts":artifacts,
        "upstream_hashes":upstream,**details}
    write_json(directory/"manifest.json",record)
    verify_bundle(directory,source,cfg,expected_key=key)
    write_json(BASE/"latest.json",{"directory":directory.name,"key":key,
        "manifest_sha256":file_sha256(directory/"manifest.json")})
    return record
