"""Discover explicit local evidence links; unresolved identities remain protected."""
from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import re

from lithiumscope.core.hashing import file_sha256
from lithiumscope.results.packaging.inventory import ROOTS, reparse

SHA = re.compile(r"^[0-9a-f]{64}$", re.I)
MAX_JSON = 16 * 1024 * 1024
RECORDS = {"run.json", "manifest.json", "summary.json", "status.json", "runs.json",
           "active_models.json", "metadata.json", "artifact_integrity.json",
           "restore_map.json", "dataset_manifest.json", "config_manifest.json",
           "prediction_manifest.json", "experiment_manifest.json", "closure_manifest.json",
           "registration.json", "reservation.json", "candidate_status.json",
           "final_fit_contract.json", "phase5_reference_preflight.json", "state.json",
           "session.json", "operation.json", "maintenance.json", "preflight.json"}


def _relative(value, root, owner, index):
    raw = value.replace("\\", "/")
    path = Path(raw)
    if path.is_absolute():
        try:
            return path.relative_to(root).as_posix()
        except ValueError:
            return None
    if re.match(r"^[A-Za-z]:/", raw) or ".." in path.parts or not path.parts:
        return None
    if path.parts[0] in ROOTS:
        return path.as_posix()
    local = (Path(owner).parent / path).as_posix()
    if local in index:
        return local
    return None


def discover(root, rows):
    """Collect explicit paths, artifact-map hashes, run/session identities and recovery map."""
    root = Path(root).resolve()
    index = {row["path"]: row for row in rows}
    by_hash, by_identity = defaultdict(list), defaultdict(set)
    for row in rows:
        if row["sha256"]:
            by_hash[row["sha256"]].append(row["path"])
        path = Path(row["path"])
        if path.name in {"run.json", "manifest.json", "summary.json", "status.json", "session.json", "operation.json"}:
            by_identity[path.parent.name].add(path.parent.as_posix())
    edges, missing, issues, records = [], [], [], {}
    seen = set()

    def link(owner, target, kind, expected=""):
        if target is None:
            return
        key = (owner, target, kind, expected)
        if key in seen:
            return
        seen.add(key)
        row = index.get(target)
        directory = target in directories
        status = "present" if row or directory else "missing"
        if expected and row:
            status = ("verified" if row["sha256"] == expected else
                      "hash_unverified" if not row["sha256"] else "hash_mismatch")
        edge = {"owner": owner, "target": target, "kind": kind,
                "expected_sha256": expected, "status": status}
        edges.append(edge)
        if status in {"missing", "hash_mismatch", "hash_unverified"}:
            missing.append(edge)

    directories = {p.as_posix() for name in index for p in Path(name).parents}
    def walk(value, owner, field=""):
        if isinstance(value, dict):
            if field in {"outputs", "artifacts", "files", "inputs"}:
                for name, digest in value.items():
                    if isinstance(digest, str) and SHA.fullmatch(digest):
                        target = _relative(name, root, owner, index)
                        if (target is None and not Path(name).is_absolute() and not re.match(r"^[A-Za-z]:", name)
                                and not name.startswith(("\\", "/")) and ".." not in Path(name.replace("\\", "/")).parts):
                            target = (Path(owner).parent / name).as_posix()
                        link(owner, target, "artifact_hash", digest.lower())
            for key, child in value.items():
                walk(child, owner, str(key))
        elif isinstance(value, list):
            for child in value:
                walk(child, owner, field)
        elif isinstance(value, str):
            if field.endswith("_sha256") and SHA.fullmatch(value):
                for target in by_hash.get(value.lower(), []):
                    if target != owner:
                        link(owner, target, "matching_hash", value.lower())
            elif field in {"run_id", "session_id", "eda_run_id", "reference_run", "reference_run_id",
                           "pilot_id", "parent_run_id", "training_run_id", "operation_id", "parent_operation_id"}:
                for target in sorted(by_identity.get(value, [])):
                    if not owner.startswith(target + "/"):
                        link(owner, target, "identity_match")
            elif "/" in value or "\\" in value:
                target = _relative(value, root, owner, index)
                if target and target != owner:
                    link(owner, target, "path_reference")

    for row in rows:
        name = row["path"]
        path = root / name
        if path.name not in RECORDS and not (path.suffix == ".json" and path.parent.name == "manifests"):
            continue
        if row["hash_state"] != "verified" or row["size_bytes"] > MAX_JSON:
            issues.append({"path": name, "reason": "record_not_verified_or_size_limit"})
            continue
        try:
            if reparse(path) or file_sha256(path) != row["sha256"]:
                raise ValueError("changed")
            record = json.loads(path.read_text(encoding="utf-8-sig"))
            if not isinstance(record, dict):
                raise ValueError("not_object")
            if file_sha256(path) != row["sha256"]:
                raise ValueError("changed")
        except (OSError, ValueError, UnicodeError):
            issues.append({"path": name, "reason": "record_unreadable_or_changed"})
            continue
        if path.name in {"run.json", "summary.json", "status.json", "active_models.json"}:
            records[name] = record
        if path.name == "restore_map.json":
            for item in record.values():
                if isinstance(item, dict) and isinstance(item.get("destination"), str):
                    link(name, _relative(item["destination"], root, name, index),
                         "historical_recovery", str(item.get("sha256", "")))
        walk(record, name)
    return edges, missing, issues, records
