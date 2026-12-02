"""Discover explicit local evidence links; unresolved identities remain protected."""
from __future__ import annotations

from collections import defaultdict
from fnmatch import fnmatchcase
import json
from pathlib import Path
import re

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.organization.relocations import canonical_reference
from lithiumscope.results.packaging.review.inventory import ROOTS, reparse
from lithiumscope.results.packaging.review.compacted_dependencies import compacted_links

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
    if path.parts[0] in ROOTS or path.parts[0] in {".test_logs", ".pytest_tmp"}:
        return path.as_posix()
    local = (Path(owner).parent / path).as_posix()
    if local in index:
        return local
    return None


_IMPORT_DIAGNOSTIC = re.compile(
    r"^(?:scripts|src)/[^:\r\n]+\.py:\d+:\s+"
    r"lithiumscope(?:\.[A-Za-z_]\w*)+\s+->\s+lithiumscope(?:\.[A-Za-z_]\w*)+$"
)


def _candidate_hash_metadata(owner, name):
    return (owner.startswith(("results/model_1/candidate_audit/", "results/model_1/experiments/data_sources/screening/")) and name in
            {"candidate_sha256", "manifest_sha256"}) or (
                owner.startswith(("results/model_1/expansion/", "results/model_1/experiments/expansion/")) and name in
                {"view_sha256", "manifest_sha256"})


def _is_import_diagnostic(owner, value):
    return (owner.startswith("results/tests/") and owner.endswith("/summary.json")
            and _IMPORT_DIAGNOSTIC.fullmatch(value.replace("\\", "/")) is not None)


def _pattern_matches(target, index):
    # Match a basename pattern within its explicit directory; no recursive glob or IO.
    path = Path(target)
    if any(c in path.parent.as_posix() for c in "*?[") or not any(c in path.name for c in "*?["):
        return []
    return sorted(name for name, row in index.items() if Path(name).parent == path.parent
                  and fnmatchcase(Path(name).name, path.name) and row["hash_state"] == "verified")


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
    aliases, catalog_issues = compacted_links(root, index)
    issues.extend(catalog_issues)
    reference_index = {**index, **aliases}

    def link(owner, target, kind, expected=""):
        if target is None:
            return
        key = (owner, target, kind, expected)
        if key in seen:
            return
        seen.add(key)
        translated = canonical_reference(target)
        if target not in reference_index and target not in directories and (translated in reference_index or translated in directories):
            target = translated
        if target in aliases:
            logical_digest, dependencies = aliases[target]
            if not expected or expected == logical_digest:
                for physical, digest in dependencies:
                    link(owner, physical, "compacted_artifact", digest)
                return
        row = index.get(target)
        directory = target in directories
        status = "present" if row or directory else "missing"
        if target in aliases and expected != aliases[target][0]:
            status = "hash_mismatch"
        if expected and row:
            status = ("verified" if row["sha256"] == expected else
                      "hash_unverified" if not row["sha256"] else "hash_mismatch")
        edge = {"owner": owner, "target": target, "kind": kind,
                "expected_sha256": expected, "status": status}
        edges.append(edge)
        if status in {"missing", "hash_mismatch", "hash_unverified"}:
            missing.append(edge)

    directories = {p.as_posix() for name in index for p in Path(name).parents}
    def walk(value, owner, field="", in_config=False):
        if isinstance(value, dict):
            if field in {"outputs", "artifacts", "files", "inputs"}:
                for name, digest in value.items():
                    if isinstance(digest, str) and SHA.fullmatch(digest):
                        target = _relative(name, root, owner, reference_index)
                        if (target is None and not Path(name).is_absolute() and not re.match(r"^[A-Za-z]:", name)
                                and not name.startswith(("\\", "/")) and ".." not in Path(name.replace("\\", "/")).parts):
                            target = (Path(owner).parent / name).as_posix()
                        if _candidate_hash_metadata(owner, name) and target not in index:
                            matches = [path for path in by_hash.get(digest.lower(), []) if path != owner]
                            if matches:
                                for path in matches:
                                    link(owner, path, "matching_hash", digest.lower())
                            else:
                                link(owner, target, "metadata_hash_reference", digest.lower())
                        else:
                            link(owner, target, "artifact_hash", digest.lower())
            for key, child in value.items():
                walk(child, owner, str(key), in_config or key == "effective_config")
        elif isinstance(value, list):
            for child in value:
                walk(child, owner, field, in_config)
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
                target = _relative(value, root, owner, reference_index)
                if target and target != owner and not _is_import_diagnostic(owner, value):
                    kind = "configuration_reference" if in_config else "path_reference"
                    if any(c in target for c in "*?["):
                        matches = _pattern_matches(target, index)
                        if matches:
                            for match in matches:
                                link(owner, match, "pattern_match")
                        else:
                            link(owner, target, "unresolved_pattern")
                    else:
                        link(owner, target, kind)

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
                # Historical scientific_folds.json may be a top-level array of fold records.
                # Keep invalid structures as issues; never rewrite the original evidence.
                if not (path.name == "scientific_folds.json" and isinstance(record, list)
                        and record and all(isinstance(item, dict) for item in record)):
                    raise ValueError("unsupported_record_structure")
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
        if (isinstance(record, dict) and name.startswith("logs/sessions/imported_")
                and len(Path(name).parts) == 4 and path.name == "manifest.json"
                and record.get("scope") == "historical_log_import"):
            # Source identities in a sealed import are provenance, not required live files.
            # The actual archived outputs remain hash-verified through the ordinary walker.
            record = {k: v for k, v in record.items() if k not in {"source_group", "source_to_copy"}}
        walk(record, name)
    return edges, missing, issues, records
