"""Preserve obsolete pytest fixtures in a non-operational, verified evidence container."""
from __future__ import annotations

import json
import os
from pathlib import Path
from uuid import uuid4

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_cleanup import _load_audit, _preflight_protection
from lithiumscope.results.packaging.cache_policy import assert_idle, safe_path, verified_file
from lithiumscope.results.packaging.inventory import git_tracked, scan
from lithiumscope.results.packaging.log_migration import _group, _related, _under, _validate_group
from lithiumscope.results.packaging.provenance import discover

CONFIRM_FIXTURES = "ARCHIVAR FIXTURES"


def _build(root, rows, graph, audit, digest):
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Git tracked inventory unavailable")
    protected, critical = _preflight_protection(root, rows)
    groups = {}
    for row in rows:
        group = _group(row["path"])
        if group and group[1] == "historical_fixture":
            groups.setdefault(group[0], []).append(row)
    result = []
    for source, members in sorted(groups.items()):
        members.sort(key=lambda r: r["path"])
        identity = canonical_json_hash({"source": source, "files": [
            {"path": r["path"], "sha256": r["sha256"]} for r in members]})[:16]
        destination = "results/tests/historical_fixtures/fixture_" + identity
        blockers = []
        if any(r["tracked"] not in (False, "False") or r["hash_state"] != "verified" for r in members):
            blockers.append("tracked_or_unverified")
        if any(_related(p, source) or _related(p, destination) for p in tracked if p):
            blockers.append("git_tracked")
        if any(_related(p, source) for p in protected):
            blockers.append("protected_input")
        if any(Path(r["path"]).name == ".active.json" for r in members):
            blockers.append("activity_marker")
        if any(_related(issue["path"], source) for issue in graph["issues"]):
            blockers.append("record_issue")
        if any(_related(e["target"], source) and not _under(e["owner"], source) for e in graph["edges"]):
            blockers.append("incoming_reference")
        if not blockers:
            try:
                _validate_group(root, source, members)
                target = safe_path(root, destination)
                if target.exists() or target.is_symlink():
                    raise ValueError("Fixture archive already exists")
            except (OSError, ValueError):
                blockers.append("changed_or_unsafe_group")
        files = [{"source": r["path"], "destination": destination + "/original/" + r["path"],
                  "sha256": r["sha256"], "size_bytes": int(r["size_bytes"]),
                  "mtime_ns": int(r["mtime_ns"])} for r in members]
        result.append({"source": source, "destination": destination, "files": files,
                       "decision": "blocked" if blockers else "review_for_archival", "blockers": blockers})
    return {"schema_version": 1, "scope": "historical_pytest_fixtures_private_archive",
            "audit": audit, "audit_manifest_sha256": digest, "critical_inputs": critical,
            "groups": result, "eligible_groups": sum(g["decision"] == "review_for_archival" for g in result),
            "archive_authorized": False, "operational_reuse_authorized": False,
            "publication_authorized": False, "fits": 0}


def plan_fixtures(audit, root=PROJECT_ROOT):
    root = Path(root).resolve(strict=True)
    rows, graph, digest = _load_audit(root, audit)
    plan = _build(root, rows, graph, Path(audit).relative_to(root).as_posix(), digest)
    directory = safe_path(root, "results/packaging/migrations/fixture_archive_" + uuid4().hex)
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "plan.json", plan)
    return directory, plan, canonical_json_hash(plan)


def _record(stream, state, group):
    stream.write(json.dumps({"state": state, "source": group["source"],
                             "destination": group["destination"]}) + "\n")
    stream.flush()
    os.fsync(stream.fileno())


def archive_fixtures(directory, identity, confirmation, root=PROJECT_ROOT, *, progress=None):
    if confirmation != CONFIRM_FIXTURES:
        raise ValueError("Explicit fixture archive confirmation required")
    root = Path(root).resolve(strict=True)
    relative = Path(directory).relative_to(root).as_posix()
    if Path(relative).parent.as_posix() != "results/packaging/migrations" or not Path(relative).name.startswith("fixture_archive_"):
        raise ValueError("Unexpected fixture plan")
    directory = safe_path(root, relative)
    plan = json.loads(safe_path(root, relative + "/plan.json").read_text(encoding="utf-8"))
    if canonical_json_hash(plan) != identity or plan["scope"] != "historical_pytest_fixtures_private_archive" or plan["archive_authorized"] is not False:
        raise ValueError("Fixture plan changed")
    assert_idle(root)
    rows, errors, known = scan(root)
    if errors or not known:
        raise ValueError("Current inventory incomplete")
    edges, _, issues, _ = discover(root, rows)
    fresh = _build(root, rows, {"edges": edges, "issues": issues}, plan["audit"], plan["audit_manifest_sha256"])
    selected = [g for g in plan["groups"] if g["decision"] == "review_for_archival"]
    if not selected or fresh["critical_inputs"] != plan["critical_inputs"] or selected != [
            g for g in fresh["groups"] if g["decision"] == "review_for_archival"]:
        raise ValueError("Fixture eligibility changed")
    completed, moved, state = [], 0, "interrupted"
    with (directory / "journal.jsonl").open("x", encoding="utf-8") as journal:
        try:
            for group in selected:
                assert_idle(root)
                original = safe_path(root, group["source"])
                container = safe_path(root, group["destination"])
                tracked, known = git_tracked(root)
                if not known or any(_related(p, group["source"]) or _related(p, group["destination"]) for p in tracked if p):
                    raise ValueError("Git protection changed")
                for row in group["files"]:
                    verified_file(root, row["source"], row["sha256"], size=row["size_bytes"],
                                  mtime=row["mtime_ns"], single_link=True)
                container.mkdir(parents=True, exist_ok=False)
                target = safe_path(root, group["destination"] + "/original/" + group["source"])
                target.parent.mkdir(parents=True, exist_ok=True)
                if original.stat().st_dev != target.parent.stat().st_dev:
                    raise ValueError("Cross-filesystem fixture archive not authorized")
                _record(journal, "intent", group)
                original.rename(target)
                try:
                    for row in group["files"]:
                        verified_file(root, row["destination"], row["sha256"], size=row["size_bytes"],
                                      mtime=row["mtime_ns"], single_link=True)
                    # Source identities are provenance, not paths to live fixture inputs.
                    write_json(container / "fixture_archive.json", {"schema_version": 1,
                               "scope": "private_historical_test_fixture", "original_group": group["source"],
                               "files": group["files"], "operational_reuse_authorized": False,
                               "publication_authorized": False})
                except (OSError, ValueError):
                    if not original.exists() and not original.is_symlink():
                        target.rename(original)
                        _record(journal, "rolled_back", group)
                    raise
                _record(journal, "verified", group)
                completed.append(group)
                moved += len(group["files"])
                if progress:
                    progress("fixtures", len(completed), len(selected), "Fixtures archivados y verificados")
            try:
                safe_path(root, ".pytest_tmp").rmdir()
            except OSError:
                pass
            state = "complete"
        finally:
            protected_ok = True
            try:
                for path, digest in plan["critical_inputs"].items():
                    verified_file(root, path, digest)
                for group in completed:
                    for row in group["files"]:
                        verified_file(root, row["destination"], row["sha256"], size=row["size_bytes"])
            except (OSError, ValueError):
                state, protected_ok = "blocked_protected_input_changed", False
            receipt = {"state": state, "plan_sha256": identity, "groups_archived": len(completed),
                       "files_moved": moved, "mappings": completed, "protected_inputs_verified": protected_ok,
                       "scientific_files_deleted": 0, "publication_authorized": False, "fits": 0}
            write_json(directory / "receipt.json", receipt)
    return receipt
