"""Materialize verified historical log copies; originals are never removed here."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_policy import assert_idle, safe_path, verified_file
from lithiumscope.results.packaging.logs.log_migration import build_log_plan, _validate_group

CONFIRM_COPY = "COPIAR LOGS"


def _record(journal, **entry):
    journal.write(json.dumps(entry, ensure_ascii=False) + "\n")
    journal.flush()
    os.fsync(journal.fileno())


def _verify_source(root, row):
    return verified_file(root, row["source"], row["sha256"], size=row["size_bytes"],
                         mtime=row["mtime_ns"], single_link=True)


def _verify_destination(root, row):
    return verified_file(root, row["destination"], row["sha256"], size=row["size_bytes"],
                         single_link=True)


def _copy_file(root, row):
    source = _verify_source(root, row)
    target = safe_path(root, row["destination"])
    target.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents overwriting any earlier evidence.
    target = safe_path(root, row["destination"])
    with source.open("rb") as incoming, target.open("xb") as outgoing:
        shutil.copyfileobj(incoming, outgoing, length=1024 * 1024)
        outgoing.flush()
        os.fsync(outgoing.fileno())
    _verify_destination(root, row)
    _verify_source(root, row)


def _seal_group(root, group, identity):
    target = safe_path(root, group["destination"])
    outputs = {}
    for row in group["files"]:
        _verify_source(root, row)
        path = _verify_destination(root, row)
        outputs[path.relative_to(target).as_posix()] = row["sha256"]
    # The archived session is a container, not a new successful scientific run.
    write_json(target / "session.json", {
        "schema_version": 1, "session_id": target.name, "state": "imported_historical",
        "process_scope": "historical_import", "originals_retained": True,
        "paths_relative_to": "session_directory", "import_manifest": "manifest.json"})
    write_json(target / "manifest.json", {
        "schema_version": 1, "state": "complete", "scope": "historical_log_import",
        "plan_sha256": identity, "source_group": group["source"], "role": group["role"],
        "source_to_copy": group["files"], "outputs": outputs, "originals_retained": True,
        "deletion_authorized": False, "fits": 0})
    return target


def apply_log_copy(directory, expected_identity, confirmation, root=PROJECT_ROOT, *, progress=None):
    if confirmation != CONFIRM_COPY:
        raise ValueError("Explicit historical log copy confirmation required")
    root = Path(root).resolve(strict=True)
    relative = Path(directory).relative_to(root).as_posix()
    if (Path(relative).parent.as_posix() != "results/packaging/migrations"
            or not Path(relative).name.startswith("log_preview_")):
        raise ValueError("Unexpected log preview location")
    directory = safe_path(root, relative)
    plan = json.loads(safe_path(root, relative + "/plan.json").read_text(encoding="utf-8"))
    if (canonical_json_hash(plan) != expected_identity or plan["copy_authorized"] is not False
            or plan["deletion_authorized"] is not False or plan["files_moved"] != 0
            or plan["scope"] != "historical_log_and_fixture_migration_preview"):
        raise ValueError("Log preview changed")
    if (directory / "copy_receipt.json").exists() or (directory / "copy_journal.jsonl").exists():
        raise ValueError("Existing copy journal requires reconciliation; no replay")
    assert_idle(root)
    fresh = build_log_plan(safe_path(root, plan["audit"]), root)
    # A marker may change its live process state; that does not authorize any new group.
    old_groups = [g for g in plan["groups"] if g["decision"] == "ready_for_copy_preview"]
    new_groups = [g for g in fresh["groups"] if g["decision"] == "ready_for_copy_preview"]
    if (old_groups != new_groups or plan["critical_inputs"] != fresh["critical_inputs"]
            or plan["audit_manifest_sha256"] != fresh["audit_manifest_sha256"]):
        raise ValueError("Eligible groups or protected evidence changed; create a new preview")
    if len(old_groups) != plan["copy_preview_groups"] or sum(len(g["files"]) for g in old_groups) != plan["copy_preview_files"]:
        raise ValueError("Invalid copy counts")
    if not old_groups:
        raise ValueError("No eligible historical log groups")
    copied, sealed, bytes_copied = 0, [], 0
    state, index_updated, protected_ok = "interrupted", False, False
    with (directory / "copy_journal.jsonl").open("x", encoding="utf-8") as journal:
        try:
            for group in old_groups:
                assert_idle(root)
                _validate_group(root, group["source"], [
                    {**row, "path": row["source"]} for row in group["files"]])
                _record(journal, state="group_intent", source=group["source"], destination=group["destination"])
                target = safe_path(root, group["destination"])
                target.mkdir(parents=True, exist_ok=False)
                for row in group["files"]:
                    _record(journal, state="file_intent", source=row["source"], destination=row["destination"])
                    _copy_file(root, row)
                    copied += 1
                    bytes_copied += row["size_bytes"]
                    _record(journal, state="file_verified", destination=row["destination"], sha256=row["sha256"])
                    if progress:
                        progress("log_copy", copied, plan["copy_preview_files"], "Copias verificadas")
                _validate_group(root, group["source"], [
                    {**row, "path": row["source"]} for row in group["files"]])
                _seal_group(root, group, expected_identity)
                sealed.append(group["destination"])
                _record(journal, state="group_sealed", destination=group["destination"])
            from lithiumscope.core.logging.catalog import rebuild_index
            index_updated = rebuild_index(safe_path(root, "logs"))
            state = "complete" if index_updated else "partial_index_pending"
        finally:
            try:
                for path, digest in plan["critical_inputs"].items():
                    verified_file(root, path, digest)
                for group in old_groups:
                    for row in group["files"]:
                        _verify_source(root, row)
                protected_ok = True
            except (OSError, ValueError):
                state = "blocked_protected_input_changed"
            write_json(directory / "copy_receipt.json", {
                "state": state, "plan_sha256": expected_identity, "files_copied": copied,
                "bytes_copied": bytes_copied, "sealed_groups": sealed, "index_updated": index_updated,
                "protected_inputs_verified": protected_ok, "critical_input_count": len(plan["critical_inputs"]),
                "originals_retained": True, "files_removed": 0, "fits": 0})
    return json.loads((directory / "copy_receipt.json").read_text(encoding="utf-8"))
