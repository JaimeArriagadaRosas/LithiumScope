"""Read-only migration planning for obsolete log roots and historical test fixtures."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path, PurePosixPath
import re
from uuid import uuid4

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.review.audit import _load_audit, _preflight_protection
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.review.inventory import git_tracked, reparse
from lithiumscope.results.packaging.logs.activity_review import inspect_marker


def _group(path):
    parts = PurePosixPath(path).parts
    if len(parts) >= 3 and parts[0] == ".test_logs" and re.fullmatch(r"pid_\d+", parts[1]):
        return "/".join(parts[:2]), "historical_test_logs"
    if len(parts) == 3 and parts[:2] == ("logs", "preboot") and re.fullmatch(
            r"preboot_[A-Za-z0-9_-]+\.json", parts[-1]):
        return path, "historical_preboot"
    if len(parts) >= 3 and parts[0] == ".pytest_tmp" and parts[1].startswith("test_"):
        return "/".join(parts[:2]), "historical_fixture"
    return None


def _under(path, group):
    return path.casefold() == group.casefold() or path.casefold().startswith(group.casefold() + "/")


def _related(a, b):
    return _under(a, b) or _under(b, a)


def _target(group, role, members):
    identity = canonical_json_hash({"source": group, "files": [
        {"path": r["path"], "sha256": r["sha256"]} for r in members]})[:16]
    if role == "historical_fixture":
        return f"results/tests/historical_fixtures/fixture_{identity}"
    # The imported container is not an original session. Original paths remain nested
    # inside it; an eventual import manifest will document provenance explicitly.
    return f"logs/sessions/imported_{identity}"


def _validate_group(root, group, members):
    """Check complete membership, including unexpected files and links."""
    import os
    source = safe_path(root, group)
    if source.is_file():
        actual = {group}
    else:
        actual = set()
        def fail(exc):
            raise exc
        for folder, dirs, files in os.walk(source, followlinks=False, onerror=fail):
            for name in dirs + files:
                path = Path(folder) / name
                if reparse(path):
                    raise ValueError("Unsafe source link")
                if name in files:
                    actual.add(path.relative_to(root).as_posix())
    if actual != {r["path"] for r in members}:
        raise ValueError("Source group differs from audit")
    for row in members:
        verified_file(root, row["path"], row["sha256"], size=int(row["size_bytes"]),
                      mtime=int(row["mtime_ns"]), single_link=True)


def build_log_plan(audit, root=PROJECT_ROOT, *, progress=None):
    root = Path(root).resolve(strict=True)
    rows, graph, audit_hash = _load_audit(root, audit)
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Git tracked inventory unavailable")
    protected, critical = _preflight_protection(root, rows)
    grouped = defaultdict(list)
    for row in rows:
        key = _group(row["path"])
        if key:
            grouped[key].append(row)
    groups = []
    for i, ((source, role), members) in enumerate(sorted(grouped.items()), 1):
        members.sort(key=lambda row: row["path"])
        reasons = []
        if any(row["tracked"] != "False" or row["hash_state"] != "verified" for row in members):
            reasons.append("tracked_or_unverified")
        if any(_related(path, source) for path in tracked if path):
            reasons.append("git_tracked")
        if any(_related(path, source) for path in protected):
            reasons.append("preflight_protected")
        markers = [inspect_marker(root, row) for row in members
                   if PurePosixPath(row["path"]).name == ".active.json"]
        if markers:
            reasons.append("activity_marker_requires_reconciliation")
        if any(_related(issue["path"], source) for issue in graph["issues"]):
            reasons.append("inventory_or_record_issue")
        external = [edge for edge in graph["edges"]
                    if _related(edge["target"], source) and not _under(edge["owner"], source)]
        if external:
            reasons.append("external_reference")
        internal_unresolved = [edge for edge in graph["edges"]
                               if _under(edge["owner"], source) and edge["status"] not in {"present", "verified"}]
        if internal_unresolved:
            reasons.append("unresolved_internal_reference")
        if not reasons:
            try:
                _validate_group(root, source, members)
            except (OSError, ValueError):
                reasons.append("changed_or_unsafe_source")
        destination = _target(source, role, members)
        try:
            path = safe_path(root, destination)
            if path.exists() or path.is_symlink():
                reasons.append("destination_already_exists")
        except (OSError, ValueError):
            reasons.append("unsafe_destination")
        files = [{"source": row["path"], "destination": destination + "/original/" + row["path"],
                  "sha256": row["sha256"], "size_bytes": int(row["size_bytes"]),
                  "mtime_ns": int(row["mtime_ns"])} for row in members]
        groups.append({"source": source, "role": role, "destination": destination,
                       "files": files, "bytes": sum(r["size_bytes"] for r in files),
                       "external_references": external, "activity_markers": markers, "blockers": reasons,
                       "decision": "blocked" if reasons else (
                           "review_fixture_retention" if role == "historical_fixture" else "ready_for_copy_preview")})
        if progress:
            progress("migration_preview", i, len(grouped), "Planificación de conjuntos históricos")
    eligible = [g for g in groups if g["decision"] == "ready_for_copy_preview"]
    plan = {"schema_version": 1, "scope": "historical_log_and_fixture_migration_preview",
            "audit": Path(audit).relative_to(root).as_posix(), "audit_manifest_sha256": audit_hash,
            "critical_inputs": critical, "groups": groups, "group_count": len(groups),
            "copy_preview_groups": len(eligible), "copy_preview_files": sum(len(g["files"]) for g in eligible),
            "copy_preview_bytes": sum(g["bytes"] for g in eligible),
            "blocked_groups": sum(g["decision"] == "blocked" for g in groups),
            "fixture_review_groups": sum(g["decision"] == "review_fixture_retention" for g in groups),
            "copy_authorized": False, "deletion_authorized": False, "files_moved": 0, "fits": 0}
    return plan


def plan_log_migration(audit, root=PROJECT_ROOT, *, progress=None):
    root = Path(root).resolve(strict=True)
    plan = build_log_plan(audit, root, progress=progress)
    output = safe_path(root, "results/packaging/migrations/log_preview_" + uuid4().hex)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "plan.json", plan)
    return output, plan
