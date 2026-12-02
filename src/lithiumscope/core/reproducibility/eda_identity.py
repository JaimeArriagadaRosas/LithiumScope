"""Reproducible EDA identities, independent of model-specific orchestration."""
from __future__ import annotations

from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import pandas as pd

from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.core.reproducibility.hashing import file_sha256


def frame_digest(frame: pd.DataFrame) -> str:
    return sha256(frame.to_csv(index=True).encode("utf-8")).hexdigest()


def _code_identity(group: str, *, full_configuration: bool = False) -> dict[str, str]:
    if group not in {"model_1", "model_2"}:
        raise ValueError("Unknown model group")
    package = Path(__file__).resolve().parents[2]
    roots = [package / group, package / "core" / "scientific", package / "datasets",
             package / "results"]
    if full_configuration:
        roots.append(package / "core" / "configuration")
    code = {p.relative_to(package).as_posix(): file_sha256(p)
            for root in roots for p in sorted(root.rglob("*.py"))}
    for name in ("core/configuration/schema.py", "core/configuration/loading.py",
                 "core/reproducibility/eda_identity.py", "reporting/figures/eda_profiles.py"):
        code[name] = file_sha256(package / name)
    return code


def signature(group: str, source: Path, config: dict, frame: pd.DataFrame, *, protocol=None) -> str:
    return canonical_json_hash({
        "model": group, "scope": "descriptive_full_dataset",
        "source_sha256": file_sha256(source), "config": config,
        "prepared_sha256": frame_digest(frame), "code": _code_identity(group),
        "schema": [(str(c), str(d)) for c, d in zip(frame.columns, frame.dtypes, strict=True)],
        "versions": {p: version(p) for p in ("numpy", "pandas", "scikit-learn", "matplotlib")},
        "protocol": protocol,
    })


def cache_key(group, source, cfg, upstream):
    return canonical_json_hash({"upstream":upstream,"config":cfg,"source_sha256":file_sha256(source),
        "code":_code_identity(group, full_configuration=True),
        "versions":{name:version(name) for name in ("matplotlib","numpy","pandas","scikit-learn")}})
