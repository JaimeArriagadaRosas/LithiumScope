"""Post-maintenance comparison against the sealed baseline and operation receipts."""
from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.review.audit import _load_audit, _preflight_protection
from lithiumscope.results.packaging.cache_policy import cache_category, safe_path, verified_file
from lithiumscope.results.packaging.review.inventory import scan, operational_source
from lithiumscope.results.packaging.review.provenance import discover

_RECEIPTS = {
    "cache": "receipt.json", "log_copy": "copy_receipt.json",
    "log_retirement": "retirement_receipt.json", "fixtures": "receipt.json",
    "results": "receipt.json", "operational": "receipt.json",
}
_PREFIXES = {
    "cache": "cache_", "log_copy": "log_preview_", "log_retirement": "log_retirement_",
    "fixtures": "fixture_archive_", "results": "result_relocation_", "operational": "operational_compact_",
}


def _load_receipts(root, receipts, baseline_digest):
    operations, mappings, copies = [], {}, []
    for kind, directory in receipts:
        relative = Path(directory).relative_to(root).as_posix()
        if (kind not in _RECEIPTS or Path(relative).parent.as_posix() != "results/packaging/migrations"
                or not Path(relative).name.startswith(_PREFIXES[kind])):
            raise ValueError("Unexpected maintenance receipt")
        plan_path = safe_path(root, relative + "/plan.json")
        receipt_path = safe_path(root, relative + "/" + _RECEIPTS[kind])
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if not isinstance(plan, dict) or not isinstance(receipt, dict):
            raise ValueError("Invalid maintenance plan or receipt structure")
        if (plan["audit_manifest_sha256"] != baseline_digest
                or receipt["plan_sha256"] != canonical_json_hash(plan)):
            raise ValueError("Maintenance receipt does not match baseline")
        operations.append({"kind": kind, "path": receipt_path.relative_to(root).as_posix(),
                           "sha256": file_sha256(receipt_path), "state": receipt["state"]})
        if kind == "operational":
            from lithiumscope.results.packaging.maintenance.operational_retention import verify_retention_receipt
            verified = verify_retention_receipt(root, Path(directory), plan, receipt)
            if mappings.keys() & verified.keys():
                raise ValueError("Duplicate operational mapping")
            mappings.update(verified)
            continue
        if kind == "cache":
            if receipt["state"] == "complete" and (
                    receipt.get("critical_inputs_verified") is not True
                    or receipt.get("files_removed") != plan["files"]
                    or receipt.get("directories_removed") != len(plan["directories"])
                    or receipt.get("files_skipped") != 0 or receipt.get("directories_skipped") != 0):
                raise ValueError("Incomplete cache receipt declared complete")
            continue
        if not isinstance(plan.get("groups"), list) or any(not isinstance(g, dict) for g in plan["groups"]):
            raise ValueError("Invalid planned groups")
        if kind in {"fixtures", "results"}:
            groups = receipt["mappings"]
            if not isinstance(groups, list) or any(g not in plan["groups"] for g in groups):
                raise ValueError("Unplanned relocation in receipt")
        else:
            field = "retired_groups" if kind == "log_retirement" else "sealed_groups"
            destinations = receipt[field]
            if not isinstance(destinations, list) or any(not isinstance(p, str) for p in destinations):
                raise ValueError("Invalid log receipt destinations")
            groups = [g for g in plan["groups"] if g["destination"] in destinations]
            if len(groups) != len(destinations) or len(set(destinations)) != len(destinations):
                raise ValueError("Unknown or duplicate log receipt destination")
        decision = {"fixtures": "review_for_archival", "results": "review_for_relocation",
                    "log_retirement": "review_for_retirement", "log_copy": "ready_for_copy_preview"}[kind]
        selected = {g["destination"] for g in plan["groups"] if g.get("decision") == decision}
        actual = {g["destination"] for g in groups}
        if len(actual) != len(groups) or not actual <= selected:
            raise ValueError("Receipt contains unauthorized or duplicate groups")
        if receipt["state"] == "complete":
            count_field = {"fixtures": "files_moved", "results": "files_moved",
                           "log_retirement": "files_removed", "log_copy": "files_copied"}[kind]
            if (not actual or actual != selected or receipt.get("protected_inputs_verified") is not True
                    or receipt.get(count_field) != sum(len(g["files"]) for g in groups)
                    or (kind == "log_copy" and receipt.get("index_updated") is not True)):
                raise ValueError("Incomplete group receipt declared complete")
        for group in groups:
            for row in group["files"]:
                verified_file(root, row["destination"], row["sha256"], size=row["size_bytes"])
                if kind == "log_copy":
                    copies.append(row)
                else:
                    if row["source"] in mappings:
                        raise ValueError("Multiple relocation mappings for one original")
                    mappings[row["source"]] = row
    return operations, mappings, copies


def _edge_key(edge, moved=None):
    moved = moved or {}
    def new(path):
        return moved[path]["destination"] if path in moved else path
    return (new(edge["owner"]), new(edge["target"]), edge["kind"],
            edge["expected_sha256"], edge["status"])


def _stable(row):
    path = row["path"]
    # Runtime-owned logging and caches can grow during this very command.
    return not cache_category(path) and (operational_source(path) or path.startswith((
        "data/", "models/", "results/", "docs/", "config/", "src/", "scripts/", "tests/",
        ".pytest_tmp/", ".test_logs/", "logs/preboot/")))


def verify_maintenance(audit, receipts=(), root=PROJECT_ROOT, *, progress=None, interrupted=False):
    root = Path(root).resolve(strict=True)
    before, graph, baseline_digest = _load_audit(root, audit)
    protection_error = None
    try:
        _, critical = _preflight_protection(root, before, verify_live=False)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        critical = {}
        protection_error = type(exc).__name__
    operations, mappings, copies = [], {}, []
    seen_receipts = set()
    for kind, directory in receipts:
        try:
            receipt_key = (kind, str(directory))
            if receipt_key in seen_receipts:
                raise ValueError("Duplicate maintenance receipt")
            seen_receipts.add(receipt_key)
            entries, moved, copied = _load_receipts(root, [(kind, directory)], baseline_digest)
            if mappings.keys() & moved.keys():
                raise ValueError("Multiple relocation mappings for one original")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            operations.append({"kind": kind, "path": Path(directory).name,
                               "state": "blocked_receipt_unverified", "reason": type(exc).__name__})
        else:
            operations.extend(entries)
            mappings.update(moved)
            copies.extend(copied)
    live, scan_errors, known = scan(root, progress=progress)
    index = {r["path"]: r for r in live}
    edges, missing, issues, _ = discover(root, live)
    findings, unverified = [], []
    if protection_error:
        findings.append({"path": "results/model_1/fine_tuning/", "reason": "critical_inventory_unverified",
                         "error": protection_error})
    protected_count = 0
    before_index = {r["path"]: r for r in before}
    for source, item in mappings.items():
        old = before_index.get(source)
        if (not old or old["sha256"] != item["sha256"]
                or int(old["size_bytes"]) != item["size_bytes"]):
            findings.append({"path": source, "reason": "relocation_not_bound_to_baseline"})
        if item.get("archived") and item.get("kind") == "test" and old and old["retention"] != "review_superseded_test":
            findings.append({"path": source, "reason": "test_retirement_not_eligible"})
        if source in index:
            findings.append({"path": source, "reason": "relocated_source_still_present"})
    for item in copies:
        old = before_index.get(item["source"])
        if (not old or old["sha256"] != item["sha256"]
                or int(old["size_bytes"]) != item["size_bytes"]):
            findings.append({"path": item["source"], "reason": "copy_not_bound_to_baseline"})
    if len({item["destination"] for item in copies}) != len(copies):
        findings.append({"path": "logs/sessions/", "reason": "duplicate_copy_destination"})
    allowed_new = {item["destination"] for item in mappings.values()}
    allowed_new.update(new["path"] for item in mappings.values() for new in item.get("generated", []))
    for item in mappings.values():
        if item["source"].startswith(".pytest_tmp/") and item["destination"].startswith(
                "results/tests/historical_fixtures/"):
            folder = item["destination"].split("/original/", 1)[0]
            allowed_new.add(folder + "/fixture_archive.json")
    for path in sorted(index.keys() - before_index.keys() - allowed_new):
        if _stable(index[path]):
            findings.append({"path": path, "reason": "unexpected_new_file"})
    stable = [r for r in before if _stable(r)]
    for i, row in enumerate(stable, 1):
        path = row["path"]
        target = mappings[path]["destination"] if path in mappings else path
        current = index.get(target)
        if path in mappings and mappings[path].get("archived"):
            continue  # Exact original bytes were verified inside the archive receipt.
        if current is None:
            findings.append({"path": path, "reason": "unexpected_missing_file"})
        elif row["hash_state"] != "verified":
            unverified.append(path)
        elif (current["hash_state"] != "verified" or current["sha256"] != row["sha256"]
              or current["size_bytes"] != int(row["size_bytes"])):
            findings.append({"path": path, "reason": "unexpected_content_change"})
        if progress and (i % 100 == 0 or i == len(stable)):
            progress("closure", i, len(stable), "Comparación de evidencias protegidas")
    for path, digest in critical.items():
        try:
            verified_file(root, path, digest)
            protected_count += 1
        except (OSError, ValueError):
            findings.append({"path": path, "reason": "critical_input_changed"})
    previous_missing = {_edge_key(e, mappings) for e in graph["edges"]
                        if e["status"] in {"missing", "hash_unverified", "hash_mismatch"}}
    new_missing = [e for e in missing if _edge_key(e) not in previous_missing]
    prior_issues = {(i["path"], i["reason"]) for i in graph["issues"]}
    new_issues = [i for i in scan_errors + issues if (i["path"], i["reason"]) not in prior_issues]
    blocked = bool(interrupted or findings or new_missing or new_issues or not known or
                   any(op["state"] not in {"complete"} for op in operations))
    report = {"schema_version": 1, "scope": "post_maintenance_integrity_comparison",
              "baseline_audit": Path(audit).relative_to(root).as_posix(),
              "baseline_manifest_sha256": baseline_digest, "state": "blocked" if blocked else (
                  "partial" if missing or issues or scan_errors or unverified else "complete"),
              "flow_interrupted": interrupted, "operations": operations, "stable_baseline_files": len(stable),
              "relocated_files_verified": len(mappings), "copied_logs_verified": len(copies),
              "critical_inventory_verified": protection_error is None,
              "critical_input_count": len(critical), "critical_inputs_verified": protected_count,
              "unexpected_changes": findings, "unverified_baseline": unverified,
              "remaining_dependencies": len(missing), "new_unresolved_dependencies": new_missing,
              "new_inventory_or_record_issues": new_issues,
              "current_inventory_files": len(live), "tracked_inventory_known": known,
              "fine_tuning_authorized": False, "final_packaging_authorized": False, "fits": 0,
              "limitations": "Runtime log files are mutable; the dependency graph is bounded and not exhaustive."}
    output = safe_path(root, "results/packaging/migrations/closure_" + uuid4().hex)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "verification.json", report)
    return output, report
