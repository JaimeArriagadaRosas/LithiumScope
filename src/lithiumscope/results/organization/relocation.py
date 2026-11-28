"""Explicit same-filesystem relocation; verify source, destination and rollback."""
from __future__ import annotations

import json
import os
from pathlib import Path

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.organization.migration import build_result_plan
from lithiumscope.results.packaging.cache_policy import assert_idle, safe_path, verified_file
from lithiumscope.results.packaging.inventory import scan, git_tracked
from lithiumscope.results.packaging.provenance import discover
from lithiumscope.results.packaging.log_migration import _related, _validate_group

CONFIRM_RELOCATION = "REORGANIZAR RESULTADOS"


def _record(journal, state, group):
    journal.write(json.dumps({"state": state, "source": group["source"],
                              "destination": group["destination"]}) + "\n")
    journal.flush()
    os.fsync(journal.fileno())


def apply_result_migration(directory, identity, confirmation, root=PROJECT_ROOT, *, progress=None):
    if confirmation != CONFIRM_RELOCATION:
        raise ValueError("Explicit result relocation confirmation required")
    root = Path(root).resolve(strict=True)
    relative = Path(directory).relative_to(root).as_posix()
    if (Path(relative).parent.as_posix() != "results/packaging/migrations"
            or not Path(relative).name.startswith("result_relocation_")):
        raise ValueError("Unexpected relocation plan")
    directory = safe_path(root, relative)
    plan = json.loads(safe_path(root, relative + "/plan.json").read_text(encoding="utf-8"))
    if (canonical_json_hash(plan) != identity or plan["relocation_authorized"] is not False
            or plan["scope"] != "self_contained_historical_result_relocation"):
        raise ValueError("Relocation plan changed")
    assert_idle(root)
    rows, errors, known = scan(root)
    if errors or not known:
        raise ValueError("Current inventory incomplete")
    edges, _, issues, _ = discover(root, rows)
    fresh = build_result_plan(root, rows, {"edges": edges, "issues": issues},
                              audit=plan["audit"], audit_hash=plan["audit_manifest_sha256"])
    eligible = [g for g in plan["groups"] if g["decision"] == "review_for_relocation"]
    if (not eligible or eligible != [g for g in fresh["groups"] if g["decision"] == "review_for_relocation"]
            or fresh["critical_inputs"] != plan["critical_inputs"]):
        raise ValueError("Relocation eligibility changed")
    completed, state = [], "interrupted"
    count = 0
    with (directory / "journal.jsonl").open("x", encoding="utf-8") as journal:
        try:
            for group in eligible:
                assert_idle(root)
                source = safe_path(root, group["source"])
                destination = safe_path(root, group["destination"])
                tracked, known = git_tracked(root)
                if not known or any(p and (_related(p, group["source"]) or _related(p, group["destination"]))
                                    for p in tracked):
                    raise ValueError("Git protection changed")
                _validate_group(root, group["source"], [
                    {**item, "path": item["source"]} for item in group["files"]])
                if destination.exists() or destination.is_symlink():
                    raise FileExistsError("Relocation destination exists")
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination = safe_path(root, group["destination"])
                if source.stat().st_dev != destination.parent.stat().st_dev:
                    raise ValueError("Cross-filesystem relocation not authorized")
                _record(journal, "intent", group)
                # Directory rename preserves the complete group and its bytes. No recursive deletion.
                source.rename(destination)
                try:
                    for item in group["files"]:
                        verified_file(root, item["destination"], item["sha256"], size=item["size_bytes"],
                                      mtime=item["mtime_ns"], single_link=True)
                except (OSError, ValueError, KeyboardInterrupt):
                    if not source.exists() and not source.is_symlink():
                        destination.rename(source)
                        _record(journal, "rolled_back", group)
                    raise
                _record(journal, "verified", group)
                completed.append(group)
                count += len(group["files"])
                if progress:
                    progress("results_relocation", len(completed), len(eligible), "Conjuntos trasladados y verificados")
            state = "complete"
        finally:
            protection = True
            try:
                for path, digest in plan["critical_inputs"].items():
                    verified_file(root, path, digest)
                for group in completed:
                    for item in group["files"]:
                        verified_file(root, item["destination"], item["sha256"], size=item["size_bytes"])
            except (OSError, ValueError):
                state, protection = "blocked_protected_input_changed", False
            receipt = {"state": state, "plan_sha256": identity, "groups_moved": len(completed),
                       "files_moved": count, "mappings": completed, "protected_inputs_verified": protection,
                       "scientific_files_deleted": 0, "fits": 0}
            write_json(directory / "receipt.json", receipt)
    return receipt
