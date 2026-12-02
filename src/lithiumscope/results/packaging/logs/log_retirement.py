"""Review and explicitly authorize retirement of verified obsolete log originals."""
from __future__ import annotations

import json
import os
from pathlib import Path
from uuid import uuid4

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.review.audit import _load_audit, _preflight_protection
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file, assert_idle
from lithiumscope.results.packaging.review.inventory import scan
from lithiumscope.results.packaging.review.provenance import discover
from lithiumscope.results.packaging.review.inventory import git_tracked, reparse, operational_source
from lithiumscope.results.packaging.logs.log_migration import _related, _under, _group, _target, _validate_group


def _read_record(root, index, relative):
    row = index.get(relative)
    if not row or row["hash_state"] != "verified":
        raise ValueError("Record absent from verified current inventory: " + relative)
    path = verified_file(root, relative, row["sha256"], size=int(row["size_bytes"]),
                         mtime=int(row["mtime_ns"]))
    result = json.loads(path.read_text(encoding="utf-8-sig"))
    verified_file(root, relative, row["sha256"], size=int(row["size_bytes"]),
                  mtime=int(row["mtime_ns"]))
    return result


def _verify_import(root, index, relative):
    manifest = _read_record(root, index, relative + "/manifest.json")
    session = _read_record(root, index, relative + "/session.json")
    if (manifest["state"] != "complete" or manifest["scope"] != "historical_log_import"
            or manifest["deletion_authorized"] is not False or manifest["originals_retained"] is not True
            or session["state"] != "imported_historical"
            or session["session_id"] != Path(relative).name
            or session["originals_retained"] is not True):
        raise ValueError("Incompatible historical import")
    members = manifest["source_to_copy"]
    if not isinstance(members, list) or not members:
        raise ValueError("Empty imported group")
    source, role = manifest["source_group"], manifest["role"]
    originals = []
    expected = {}
    for item in members:
        path = item["source"]
        if (_group(path) != (source, role) or role not in {"historical_preboot", "historical_test_logs"}
                or item["destination"] != relative + "/original/" + path
                or item["destination"] in expected):
            raise ValueError("Unexpected historical mapping")
        old = index.get(path)
        copy = index.get(item["destination"])
        if (not old or not copy or old["hash_state"] != "verified" or copy["hash_state"] != "verified"
                or old["sha256"] != item["sha256"] or copy["sha256"] != item["sha256"]
                or int(old["size_bytes"]) != item["size_bytes"] or int(copy["size_bytes"]) != item["size_bytes"]):
            raise ValueError("Original or copy differs from current inventory")
        verified_file(root, item["destination"], item["sha256"], size=item["size_bytes"], single_link=True)
        originals.append(old)
        expected[item["destination"]] = item["sha256"]
    originals.sort(key=lambda r: r["path"])
    if relative != _target(source, role, originals):
        raise ValueError("Imported group identity differs")
    if manifest["outputs"] != {path[len(relative) + 1:]: digest for path, digest in expected.items()}:
        raise ValueError("Imported manifest output set differs")
    if len({row["path"] for row in originals}) != len(members):
        raise ValueError("Duplicate original mapping")
    _validate_group(root, source, originals)
    return source, originals, manifest


def build_retirement_plan(audit, root=PROJECT_ROOT, *, progress=None):
    root = Path(root).resolve(strict=True)
    rows, graph, audit_hash = _load_audit(root, audit)
    protected, critical = _preflight_protection(root, rows)
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Git tracked inventory unavailable")
    index = {row["path"]: row for row in rows}
    imports = sorted({str(Path(row["path"]).parent.as_posix()) for row in rows
                      if row["path"].startswith("logs/sessions/imported_")
                      and len(Path(row["path"]).parts) == 4
                      and row["path"].endswith("/manifest.json")})
    review = []
    for i, destination in enumerate(imports, 1):
        entry = {"destination": destination, "decision": "blocked", "blockers": [],
                 "source": None, "files": [], "references": [], "deletion_authorized": False}
        try:
            source, members, manifest = _verify_import(root, index, destination)
            entry.update(source=source, files=manifest["source_to_copy"])
            if any(row["tracked"] != "False" for row in members) or any(
                    _related(path, source) for path in tracked if path):
                entry["blockers"].append("git_tracked")
            if any(_related(path, source) for path in protected):
                entry["blockers"].append("preflight_protected")
            if any(Path(row["path"]).name == ".active.json" for row in members):
                entry["blockers"].append("activity_marker")
            if any(_related(issue["path"], source) or _related(issue["path"], destination)
                   for issue in graph["issues"]):
                entry["blockers"].append("record_or_inventory_issue")
            # Provenance on the sealed import manifest is a historical identity, not
            # an operational dependency. References from copied payloads still count.
            entry["references"] = [edge for edge in graph["edges"]
                                   if _related(edge["target"], source)
                                   and not _under(edge["owner"], source)
                                   and not (edge["owner"] == destination + "/manifest.json"
                                            and edge["kind"] in {"path_reference", "matching_hash"}
                                            and edge["target"] in {source, *(row["path"] for row in members)})]
            if entry["references"]:
                entry["blockers"].append("external_or_copied_payload_reference")
            if not entry["blockers"]:
                entry["decision"] = "review_for_retirement"
        except (OSError, ValueError, KeyError, TypeError) as exc:
            entry["blockers"].append("import_verification_failed:" + type(exc).__name__)
        review.append(entry)
        if progress:
            progress("log_retirement_review", i, len(imports), "Verificación posterior de importaciones")
    plan = {"schema_version": 1, "scope": "historical_log_retirement_review_only",
            "audit": Path(audit).relative_to(root).as_posix(), "audit_manifest_sha256": audit_hash,
            "critical_inputs": critical, "groups": review, "groups_reviewed": len(review),
            "groups_for_manual_retirement_review": sum(g["decision"] == "review_for_retirement" for g in review),
            "deletion_authorized": False, "files_removed": 0,
            "limitations": "Detected graph is not exhaustive. Dynamic or opaque references require review."}
    return plan


def plan_log_retirement(audit, root=PROJECT_ROOT, *, progress=None):
    root = Path(root).resolve(strict=True)
    plan = build_retirement_plan(audit, root, progress=progress)
    output = safe_path(root, "results/packaging/migrations/log_retirement_" + uuid4().hex)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "plan.json", plan)
    return output, plan, canonical_json_hash(plan)


CONFIRM_RETIREMENT = "RETIRAR LOGS COPIADOS"


def _live_references(root, graph, group, rows):
    source, destination = group["source"], group["destination"]
    members = {r["source"] for r in group["files"]}
    if any(_related(issue["path"], source) or _related(issue["path"], destination)
           for issue in graph["issues"]):
        raise ValueError("Current source or copy scan incomplete")
    for edge in graph["edges"]:
        if not _related(edge["target"], source) or _under(edge["owner"], source):
            continue
        if (edge["owner"] == destination + "/manifest.json"
                and edge["kind"] in {"matching_hash", "path_reference"}
                and edge["target"] in members | {source}):
            continue
        raise ValueError("Current reference to original: " + source)
    # Detect explicit references in current producers, not just JSON manifests.
    # A dynamic reference is not excluded by this check; operator confirmation is required.
    for row in rows:
        relative = row["path"]
        if not operational_source(relative):
            continue
        if row["hash_state"] != "verified":
            raise ValueError("Unverified producer prevents retirement")
        text = verified_file(root, relative, row["sha256"]).read_text(encoding="utf-8-sig")
        normalized = text.replace("\\", "/").casefold()
        verified_file(root, relative, row["sha256"])
        if source.casefold() in normalized or any(path.casefold() in normalized for path in members):
            raise ValueError("Producer contains original path: " + relative)


def _event(journal, payload):
    journal.write(json.dumps(payload, ensure_ascii=False) + "\n")
    journal.flush()
    os.fsync(journal.fileno())


def apply_log_retirement(directory, expected_identity, confirmation, root=PROJECT_ROOT, *, progress=None):
    if confirmation != CONFIRM_RETIREMENT:
        raise ValueError("Explicit retirement confirmation required")
    root = Path(root).resolve(strict=True)
    relative = Path(directory).relative_to(root).as_posix()
    if (Path(relative).parent.as_posix() != "results/packaging/migrations"
            or not Path(relative).name.startswith("log_retirement_")):
        raise ValueError("Unexpected retirement plan directory")
    directory = safe_path(root, relative)
    plan = json.loads(safe_path(root, relative + "/plan.json").read_text(encoding="utf-8"))
    if (canonical_json_hash(plan) != expected_identity or plan["deletion_authorized"] is not False
            or plan["scope"] != "historical_log_retirement_review_only"):
        raise ValueError("Retirement plan changed")
    assert_idle(root)
    fresh = build_retirement_plan(safe_path(root, plan["audit"]), root)
    if fresh != plan:
        raise ValueError("Retirement eligibility changed")
    groups = [g for g in plan["groups"] if g["decision"] == "review_for_retirement"]
    if not groups:
        raise ValueError("No reviewed originals eligible")
    live, scan_errors, known = scan(root)
    if not known or scan_errors:
        raise ValueError("Current inventory incomplete")
    edges, _, issues, _ = discover(root, live)
    graph = {"edges": edges, "issues": issues}
    index = {row["path"]: {**row, "tracked": str(row["tracked"])} for row in live}
    for group in groups:
        source, originals, manifest = _verify_import(root, index, group["destination"])
        if source != group["source"] or manifest["source_to_copy"] != group["files"]:
            raise ValueError("Current source membership changed")
        if any(row["tracked"] != "False" for row in originals):
            raise ValueError("Source now tracked")
        _live_references(root, graph, group, live)
    total = sum(len(g["files"]) for g in groups)
    removed, released, retired = 0, 0, []
    state, protected_ok = "interrupted", False
    with (directory / "retirement_journal.jsonl").open("x", encoding="utf-8") as journal:
        try:
            for group in groups:
                assert_idle(root)
                tracked, known = git_tracked(root)
                if not known or any(p and _related(p, group["source"]) for p in tracked):
                    raise ValueError("Git protection changed before retirement")
                _validate_group(root, group["source"], [
                    {**row, "path": row["source"]} for row in group["files"]])
                for row in group["files"]:
                    original = verified_file(root, row["source"], row["sha256"], size=row["size_bytes"],
                                             mtime=row["mtime_ns"], single_link=True)
                    verified_file(root, row["destination"], row["sha256"], size=row["size_bytes"], single_link=True)
                    _event(journal, {"state": "intent", "source": row["source"], "copy": row["destination"],
                                     "sha256": row["sha256"]})
                    original.unlink()
                    removed += 1
                    released += row["size_bytes"]
                    _event(journal, {"state": "retired", "source": row["source"], "copy": row["destination"]})
                    if progress:
                        progress("log_retirement", removed, total, "Originales retirados con copia verificada")
                # Remove only now-empty ancestors under the explicit old root.
                directories = set()
                for row in group["files"]:
                    for path in Path(row["source"]).parents:
                        relative_dir = path.as_posix()
                        if relative_dir == ".test_logs" or relative_dir.startswith(".test_logs/") or relative_dir == "logs/preboot":
                            directories.add(relative_dir)
                tracked, known = git_tracked(root)
                if not known:
                    raise ValueError("Git inventory unavailable after retirement")
                for name in sorted(directories, key=lambda p: (-len(Path(p).parts), p)):
                    if any(_related(t, name) for t in tracked if t):
                        continue
                    path = safe_path(root, name)
                    try:
                        path.rmdir()
                    except OSError:
                        pass
                retired.append(group["destination"])
            state = "complete"
        finally:
            try:
                for path, digest in plan["critical_inputs"].items():
                    verified_file(root, path, digest)
                for group in groups:
                    for row in group["files"]:
                        verified_file(root, row["destination"], row["sha256"], size=row["size_bytes"])
                protected_ok = True
            except (OSError, ValueError):
                state = "blocked_protected_input_changed"
            receipt = {"state": state, "plan_sha256": expected_identity, "files_removed": removed,
                       "bytes_removed": released, "retired_groups": retired, "protected_inputs_verified": protected_ok,
                       "scientific_files_removed": 0, "fits": 0}
            write_json(directory / "retirement_receipt.json", receipt)
    return receipt
