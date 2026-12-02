"""Verify the predeclared experiment and reconstruct exactly its prepared inputs."""
from __future__ import annotations

from dataclasses import asdict
from importlib.metadata import version
import json
from pathlib import Path
import sys

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.core.execution.resume import _scientific_code_fingerprint
from lithiumscope.core.reproducibility.checkpoint_identity import _data_identity
from lithiumscope.datasets.management.snapshots import verify_snapshot
from lithiumscope.datasets.management.sources.local import local_training_source
from lithiumscope.model_1.diagnostics.data_lifecycle import prepared_reference
from lithiumscope.model_1.preparation.policy import CANDIDATE_POLICY, GROUPED_POLICY
from lithiumscope.model_1.preparation.training_data import prepare_training_data
from . import paired_plan as design

REVIEWED_PLAN = "776a70d6033d2a62bcebd4ca248e0387e4f0fd9df41bcf34d91b61b82ab25f67"


def read_plan(folder, *, expected_id=REVIEWED_PLAN):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest["plan_id"] != expected_id or set(manifest["artifacts"]) != {"plan.json", "report.json"}:
        raise ValueError("Unreviewed plan manifest")
    for name, digest in manifest["artifacts"].items():
        if file_sha256(folder / name) != digest:
            raise ValueError("Plan artifact hash mismatch: " + name)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
    if (canonical_json_hash(plan) != expected_id or report["plan_id"] != expected_id
            or report["state"] != "plan_ready" or report["fits"] != 0
            or plan["training_admission_authorized"] is not False):
        raise ValueError("Plan identity or no-fit state differs")
    return plan


def require_authorization(execute, authorization):
    if execute and authorization != REVIEWED_PLAN:
        raise ValueError("Explicit authorization for the reviewed plan is required")
    if not execute and authorization is not None:
        raise ValueError("Authorization is only valid with explicit execution")


def reconstruct(plan, metadata_folder, analytical_folder, historical_folder):
    frozen = local_training_source("model_1")
    cfg = load_config("model_1")
    code = _scientific_code_fingerprint("model_1")
    environment = {"python": sys.version.split()[0],
                   **{p: version(p) for p in ("numpy", "pandas", "scikit-learn", "joblib")}}
    if (canonical_json_hash(plan) != REVIEWED_PLAN or plan["config"] != cfg
            or plan["code_sha256"] != code or plan["environment"] != environment
            or plan["planner_sha256"] != file_sha256(Path(design.__file__))
            or plan["algorithms"] != design.PARAMETERS or plan["thread_budget"] != 4
            or plan["planned_fits"] != 40):
        raise ValueError("Reviewed code, environment or parameters differ")
    metadata = verify_snapshot(metadata_folder)
    analytical = verify_snapshot(analytical_folder)
    if (metadata["version_id"] != design.CANDIDATE or metadata["data_sha256"] != design.METADATA_SHA
            or analytical["version_id"] != design.VERSION or analytical["data_sha256"] != design.DATA_SHA
            or file_sha256(frozen) != design.FROZEN_SHA
            or historical_folder.name != plan["historical_prepared_id"]
            or file_sha256(historical_folder / "manifest.json") != plan["historical_manifest_sha256"]):
        raise ValueError("Reviewed input sources differ")
    reference = prepared_reference(historical_folder, design.FROZEN_SHA)
    meta_path, analytical_path = metadata_folder / "dataset.csv", analytical_folder / "dataset.csv"
    arms = dict(zip(design.ARMS, [
        prepare_training_data(frozen),
        prepare_training_data(meta_path),
        prepare_training_data(meta_path, preparation_policy=CANDIDATE_POLICY),
        prepare_training_data(analytical_path, preparation_policy=GROUPED_POLICY),
    ], strict=True))
    changes, partitions = design.compare_arms(arms, reference)
    identities = {name: {"schema": asdict(item.schema), "matrix": _data_identity(item.x),
                         "target": _data_identity(item.y), "rows": len(item.x)}
                  for name, item in arms.items()}
    if (changes != plan["changes"] or partitions != plan["partitions"] or identities != plan["arms"]
            or _data_identity(arms["D_analytical"].groups) != plan["group_identity"]):
        raise ValueError("Reconstructed matrices or partitions differ from reviewed plan")
    if (verify_snapshot(metadata_folder) != metadata or verify_snapshot(analytical_folder) != analytical
            or file_sha256(frozen) != design.FROZEN_SHA or load_config("model_1") != cfg
            or _scientific_code_fingerprint("model_1") != code
            or file_sha256(historical_folder / "manifest.json") != plan["historical_manifest_sha256"]):
        raise ValueError("Inputs changed during reconstruction")
    return arms
