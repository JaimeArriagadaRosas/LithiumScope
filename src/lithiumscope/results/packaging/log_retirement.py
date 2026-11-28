"""Post-copy review only: verified archival copies do not authorize source deletion."""
from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_cleanup import _load_audit, _preflight_protection
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.inventory import git_tracked, reparse
from lithiumscope.results.packaging.log_migration import _related, _under, _group, _target, _validate_group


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


def plan_log_retirement(audit, root=PROJECT_ROOT, *, progress=None):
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
    output = safe_path(root, "results/packaging/migrations/log_retirement_" + uuid4().hex)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "plan.json", plan)
    return output, plan, canonical_json_hash(plan)
