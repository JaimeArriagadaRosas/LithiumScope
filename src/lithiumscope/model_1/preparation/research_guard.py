"""Fail closed at M1 training boundaries for reviewed research-only inputs."""
from __future__ import annotations

import json
from pathlib import Path

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.model_1.preparation.policy import resolve_preparation_policy

RESEARCH_DIGESTS = frozenset({
    "7bee44de5c8e247d248e17eab1cfd2e2caab4bff63e2a7b8dc50c1c50a31cfd5",
    "093462406df09844711222144de8bb1c2d06fcc32f31957961d3246b5a7f5c82",
})


def require_training_admission(*, schema=None, source_sha256=None):
    if schema is not None:
        policy = resolve_preparation_policy(getattr(schema, "preparation_policy", None),
                                            getattr(schema, "preparation_version", 1))
        if policy is not None and policy.research_only:
            raise ValueError("Research-only preparation policy is not authorized for estimator training")
    if source_sha256 in RESEARCH_DIGESTS:
        raise ValueError("Research-only dataset is not authorized for estimator training")


def require_training_source(path):
    path = Path(path)
    require_training_admission(source_sha256=file_sha256(path))
    # Also recognize newly built research snapshots, rather than only known hashes.
    manifest = path.parent / "manifest.json"
    if path.name == "dataset.csv" and manifest.is_file():
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        policy = payload.get("identity", {}).get("policy", {})
        if (policy.get("training_admission_authorized") is False
                or policy.get("scope") == "metadata_only"):
            raise ValueError("Research-only dataset is not authorized for estimator training")
