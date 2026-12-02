"""Organize staged historical derivatives and reconcile explicit file hash contracts.

Keep project-relative payload paths. Never change frozen operational evidence.
Unbound hashes, external dependencies and incomplete historical runs are reported.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
from uuid import uuid4

from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.history.historical_portability import _unique_object, verify_derivative
from lithiumscope.results.packaging.review.privacy_audit import LIMIT, inspect_text
from lithiumscope.core.reproducibility import canonical_json_hash

MAP_FIELDS = {"outputs", "artifacts", "files", "inputs"}
RECOVERED_DEPENDENCIES = {'data/processed/model_2/training_manifest.csv': 'results/packaging/historical/dependencies/model_2/training_20260920_195933_m0300/training_manifest.csv', 'logs/training/session_20261106T141637_156651Z': 'results/packaging/historical/dependencies/model_1/training_20261106_111653_m0300/log_session'}
RECOVERY_RECEIPT = 'results/packaging/historical/dependencies/dependency_receipt.json'
ROOTS = {"results", "data", "models", "logs", "config", "docs", "src", "scripts", "tests"}
HEX = re.compile(r"^[0-9a-f]{64}$", re.I)


def _pointer_segment(value):
    return str(value).replace("~", "~0").replace("/", "~1")


def _digest(raw):
    return sha256(raw).hexdigest()


def _read_json(raw):
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return json.loads(raw.decode(encoding), object_pairs_hook=_unique_object)


def _layout(relative):
    parts = PurePosixPath(relative).parts
    if len(parts) >= 5 and parts[0] == "results" and parts[1] in {"model_1", "model_2"}:
        return parts[1], parts[2], parts[3]
    if len(parts) >= 5 and parts[:3] == ("results", "generalization", "model_1_oasis_like"):
        return "model_1", "generalization", parts[3]
    if len(parts) >= 5 and parts[:3] == ("results", "scientific_simulations", "sentinel_methodology_20261112"):
        return "model_2", "sentinel_methodology", parts[2]
    return "unclassified", "historical", parts[1]


def _path(value, owner, selected, root, *, explicit=False):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        return None
    p = PurePosixPath(value)
    if p.is_absolute() or ".." in p.parts or not p.parts or value != p.as_posix():
        return None
    if p.parts[0] in ROOTS:
        relative = value
    else:
        relative = (PurePosixPath(owner).parent / p).as_posix()
        if not explicit and relative not in selected:
            return None
    relative = RECOVERED_DEPENDENCIES.get(relative, relative)
    safe_path(root, relative)
    return relative


def _load_stage(root, stage, source_rows, map_digest):
    stage = Path(stage)
    stage = stage if stage.is_absolute() else root / stage
    relative = stage.relative_to(root).as_posix()
    if (PurePosixPath(relative).parent.as_posix() != "results/packaging/migrations"
            or not stage.name.startswith("history_portable_")):
        raise ValueError("Expected a historical portability stage")
    stage = safe_path(root, relative)
    if not stage.is_dir():
        raise ValueError("Historical portability stage unavailable")
    report_path = safe_path(root, relative + "/portability_report.json")
    raw = report_path.read_bytes()
    report = _read_json(raw)
    if (report["scope"] != "historical_portability_staging"
            or report["recovery_map_sha256"] != map_digest
            or not report["all_selected_text_screened"]
            or report["originals_modified"] is not False):
        raise ValueError("Incomplete portability stage or changed recovery map")
    expected = {r["path"]: r["sha256"] for r in source_rows}
    items = report["files"]
    if (report["source_count"] != len(expected) or len(items) != len(expected)
            or {r["source"]: r["original_sha256"] for r in items} != expected):
        raise ValueError("Historical selection differs")
    payload = {}
    for item in items:
        path = item["source"]
        if item["state"] not in {"portable_derivative", "unchanged_verified"} or item["findings"]:
            raise ValueError("Blocked historical file")
        original = verified_file(root, path, expected[path])
        if original.stat().st_size > LIMIT:
            raise ValueError("Historical original exceeds inspection limit")
        original_bytes = original.read_bytes()
        if _digest(original_bytes) != expected[path]:
            raise ValueError("Historical original changed")
        if item["state"] == "unchanged_verified" and item["portable_sha256"] != expected[path]:
            raise ValueError("Unchanged historical file has a different checksum")
        staged = verified_file(root, relative + "/copies/" + path, item["portable_sha256"])
        if staged.stat().st_size > LIMIT:
            raise ValueError("Historical file exceeds inspection limit")
        payload[path] = staged.read_bytes()
        if _digest(payload[path]) != item["portable_sha256"]:
            raise ValueError("Staged bytes changed")
        raw_text = payload[path].decode("utf-16" if payload[path].startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
        if inspect_text(raw_text):
            raise ValueError("Staged text contains privacy findings")
        verify_derivative(original_bytes, payload[path], Path(path).suffix.lower(), root, item)
    return payload, report, _digest(raw)


def reconcile_history(root, stage, source_rows, *, map_digest, apply=False):
    root = Path(root).resolve(strict=True)
    payload, stage_report, stage_hash = _load_stage(root, stage, source_rows, map_digest)
    original = {r["path"]: r["sha256"] for r in source_rows}
    staged = {p: _digest(raw) for p, raw in payload.items()}
    by_hash = defaultdict(set)
    for p, digest in original.items():
        by_hash[digest].add(p)
    final, active = {}, set()
    links, changes, blockers, unbound = [], [], [], []
    external = set()

    def issue(owner, target, reason):
        blockers.append({"owner": owner, "target": target, "reason": reason})

    def contract(owner, reference, digest, field):
        target = _path(reference, owner, payload, root, explicit=True)
        if target is None:
            issue(owner, field, "unrecognized_hash_path")
            return digest
        edge = {"owner": owner, "target": target, "field": field,
                "historical_sha256": digest, "portable_sha256": None}
        links.append(edge)
        if target in payload:
            if digest.lower() != original[target]:
                issue(owner, target, "original_hash_conflict")
                return digest
            if target in active:
                issue(owner, target, "cyclic_hash_contract")
                return digest
            replacement = _digest(render(target))
            edge["portable_sha256"] = replacement
            edge["state"] = "verified_internal"
            if replacement != digest:
                changes.append({"owner": owner, "target": target, "field": field,
                                "original_sha256": digest, "portable_sha256": replacement})
            return replacement
        external.add(target)
        try:
            verified_file(root, target, digest.lower())
        except (OSError, ValueError):
            edge["state"] = "external_missing_or_hash_conflict"
            issue(owner, target, "external_missing_or_hash_conflict")
        else:
            edge["state"] = "verified_external_not_included"
        return digest

    def walk(value, owner, field=""):
        if isinstance(value, dict):
            result = {}
            for key, child in value.items():
                location = field + "/" + _pointer_segment(key)
                if key in MAP_FIELDS and isinstance(child, dict):
                    result[key] = {name: contract(owner, name, digest, location + "/" + _pointer_segment(name))
                                   if isinstance(digest, str) and HEX.fullmatch(digest)
                                   else walk(digest, owner, location + "/" + _pointer_segment(name))
                                   for name, digest in child.items()}
                elif isinstance(child, str) and HEX.fullmatch(child) and key.endswith("_sha256"):
                    prefix = key[:-7]
                    candidates = {value[k] for k in (prefix + "_path", prefix + "_file", prefix)
                                  if isinstance(value.get(k), str) and
                                  _path(value[k], owner, payload, root, explicit=True) is not None}
                    if len(candidates) == 1:
                        result[key] = contract(owner, next(iter(candidates)), child, location)
                    elif len(candidates) > 1:
                        issue(owner, location, "ambiguous_hash_path")
                        result[key] = child
                    else:
                        # Do not globally replace hashes: dataset signatures and run identities
                        # are not equivalent to an artifact's checksum.
                        unbound.append((owner, location, child))
                        result[key] = child
                else:
                    result[key] = walk(child, owner, location)
            return result
        if isinstance(value, list):
            return [walk(item, owner, field + "/" + str(i)) for i, item in enumerate(value)]
        if isinstance(value, str):
            target = _path(value, owner, payload, root)
            if target and target != owner and target not in payload:
                external.add(target)
                if not safe_path(root, target).exists():
                    issue(owner, target, "historical_path_missing")
            if value in RECOVERED_DEPENDENCIES:
                return target
        return value

    def render(path):
        if path in final:
            return final[path]
        active.add(path)
        raw = payload[path]
        if path.endswith(".json"):
            value = _read_json(raw)
            updated = walk(value, path)
            if updated != value:
                raw = (json.dumps(updated, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        final[path] = raw
        active.remove(path)
        return raw

    for path in sorted(payload):
        render(path)
    for owner, field, digest in unbound:
        if any(_digest(final[path]) != original[path] for path in by_hash.get(digest.lower(), ())):
            issue(owner, field, "unbound_hash_matches_modified_historical_artifact")
    # Retain earlier normalized-path observations even if they occurred in CSV.
    for item in stage_report["files"]:
        for target in item["references"]:
            target = RECOVERED_DEPENDENCIES.get(target, target)
            if target not in payload:
                external.add(target)
                if not safe_path(root, target).exists():
                    issue(item["source"], target, "historical_path_missing")
    if external.intersection(RECOVERED_DEPENDENCIES.values()):
        external.add(RECOVERY_RECEIPT)
    files, groups = [], defaultdict(list)
    for path, raw in sorted(final.items()):
        model, category, run = _layout(path)
        if model == "unclassified":
            issue(path, path, "unclassified_historical_layout")
        record = {"source": path, "archive_path": "workspace/" + path,
                  "model": model, "category": category, "run_id": run,
                  "original_sha256": original[path], "staged_sha256": staged[path],
                  "portable_sha256": _digest(raw), "bytes": len(raw)}
        files.append(record)
        groups[(model, category, run)].append(record["archive_path"])
        verified_file(root, path, original[path])
    report = {"schema_version": 1, "scope": "organized_historical_derivative",
              "recovery_map_sha256": map_digest, "portability_report_sha256": stage_hash,
              "files": files, "groups": [{"model": key[0], "category": key[1], "run_id": key[2],
                                           "files": paths} for key, paths in sorted(groups.items())],
              "hash_links": links, "hash_changes": changes, "blockers": blockers,
              "blocker_counts": dict(Counter(b["reason"] for b in blockers)),
              "external_references": sorted(external), "unbound_identity_fields": len(unbound),
              "internal_hash_contracts_reconciled": not blockers,
              "restoration_verified": False, "package_authorized": False,
              "originals_modified": False, "complete_run_archives": False}
    if not apply:
        return None, report
    output = safe_path(root, "results/packaging/migrations/history_organized_" + uuid4().hex)
    output.mkdir(parents=True, exist_ok=False)
    for record in files:
        target = safe_path(root, output.relative_to(root).as_posix() + "/" + record["archive_path"])
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(final[record["source"]])
        verified_file(root, target.relative_to(root).as_posix(), record["portable_sha256"])
    report["report_identity"] = canonical_json_hash(report)
    write_json(output / "organization_report.json", report)
    return output, report
