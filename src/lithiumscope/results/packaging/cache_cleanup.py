"""Preview and explicitly confirm cache-only deletion against a verified inventory."""
from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from uuid import uuid4

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.organization.relocations import canonical_reference
from lithiumscope.results.packaging.cache_policy import assert_idle, cache_category, safe_path, verified_file
from lithiumscope.results.packaging.inventory import git_tracked
from lithiumscope.results.packaging.residual_directories import plan_directories, remove_empty, permitted

CONFIRMATION = "LIMPIAR CACHE"


def _read(root, relative, digest=None):
    path = safe_path(root, relative) if digest is None else verified_file(root, relative, digest)
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _relative(root, path):
    return Path(path).relative_to(root).as_posix()


def _load_audit(root, directory):
    relative = _relative(root, directory)
    if Path(relative).parent.as_posix() != "results/packaging/audits":
        raise ValueError("Expected a local audit directory")
    manifest_path = relative + "/manifest.json"
    manifest = _read(root, manifest_path)
    if (manifest["scope"] != "local_inventory_no_mutation_of_inputs"
            or manifest["tracked_inventory_known"] is not True or manifest["files_deleted"] != 0):
        raise ValueError("Audit cannot authorize a cleanup preview")
    for name in ("inventory.csv", "dependencies.json", "missing_artifacts.csv"):
        verified_file(root, relative + "/" + name, manifest["outputs"][name])
    with verified_file(root, relative + "/inventory.csv", manifest["outputs"]["inventory.csv"]).open(
            encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != manifest["files"] or len({row["path"] for row in rows}) != len(rows):
        raise ValueError("Incomplete inventory")
    dependencies = _read(root, relative + "/dependencies.json", manifest["outputs"]["dependencies.json"])
    return rows, dependencies, file_sha256(safe_path(root, manifest_path))


def _preflight_protection(root, rows, *, verify_live=True):
    prefix = "results/model_1/fine_tuning/preflight_"
    reports = [r for r in rows if r["path"].startswith(prefix) and r["path"].endswith("/preflight.json")]
    protected = set()
    latest = {}
    if not reports:
        # Other workspaces may not have reached M1 fine-tuning.
        return protected, latest
    reports.sort(key=lambda row: (int(row["mtime_ns"]), row["path"]))
    for row in reports:
        if row["hash_state"] != "verified":
            raise ValueError("Unverified preflight")
        report = _read(root, row["path"], row["sha256"])
        if report["state"] != "complete" or report["fits"] != 0 or not report["inputs"]:
            raise ValueError("Invalid preflight")
        protected.add(row["path"])
        # Preserve frozen logical identities, but verify/protect their current physical paths.
        current = {}
        for logical, digest in report["inputs"].items():
            physical = canonical_reference(logical)
            if physical in current and current[physical] != digest:
                raise ValueError("Conflicting digests for relocated preflight input")
            current[physical] = digest
            protected.update((logical, physical))
        if row["path"] in current and current[row["path"]] != row["sha256"]:
            raise ValueError("Conflicting preflight report identity")
        latest = {**current, row["path"]: row["sha256"]}
    if verify_live:
        for path, digest in latest.items():
            verified_file(root, path, digest)
    return protected, latest


def _related(relative, protected):
    value = relative.casefold()
    return any(value == item or value.startswith(item + "/") or item.startswith(value + "/")
               for item in protected)


def plan_cache_cleanup(directory, root=PROJECT_ROOT, *, progress=None):
    root = Path(root).resolve(strict=True)
    rows, dependencies, audit_hash = _load_audit(root, directory)
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Git tracked inventory unavailable")
    protected, critical = _preflight_protection(root, rows)
    protected.update(edge["target"] for edge in dependencies["edges"])
    protected.update(issue["path"] for issue in dependencies["issues"])
    protected = {str(p).replace("\\", "/").casefold() for p in protected}
    tracked = {p.casefold() for p in tracked}
    candidates, skipped = [], Counter()
    for index, row in enumerate(rows, 1):
        if progress and (index % 100 == 0 or index == len(rows)):
            progress("preview", index, len(rows), "Clasificación de candidatos")
        relative = row["path"]
        category = cache_category(relative)
        if category is None:
            continue
        if (row["tracked"] != "False" or relative.casefold() in tracked
                or row["hash_state"] != "verified" or _related(relative, protected)):
            skipped["tracked_linked_or_unverified"] += 1
            continue
        try:
            verified_file(root, relative, row["sha256"], size=int(row["size_bytes"]),
                          mtime=int(row["mtime_ns"]), single_link=True)
        except (OSError, ValueError):
            skipped["changed_or_unsafe"] += 1
            continue
        candidates.append({"path": relative, "category": category, "sha256": row["sha256"],
                           "size_bytes": int(row["size_bytes"]), "mtime_ns": int(row["mtime_ns"])})
    directories = plan_directories(root, candidates, rows, protected | tracked)
    plan = {"schema_version": 2, "scope": "regenerable_cache_only", "authorized": False,
            "audit": _relative(root, directory), "audit_manifest_sha256": audit_hash,
            "critical_inputs": critical, "files": len(candidates),
            "bytes": sum(row["size_bytes"] for row in candidates),
            "categories": dict(Counter(row["category"] for row in candidates)),
            "candidates": candidates, "directories": directories, "skipped": dict(skipped), "scientific_deletion_authorized": False}
    output = safe_path(root, "results/packaging/migrations/cache_" + uuid4().hex)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "plan.json", plan)
    return output, plan, canonical_json_hash(plan)


def apply_cache_cleanup(directory, expected_identity, confirmation, root=PROJECT_ROOT, *, progress=None):
    if confirmation != CONFIRMATION:
        raise ValueError("Explicit cache cleanup confirmation required")
    root = Path(root).resolve(strict=True)
    relative = _relative(root, directory)
    if Path(relative).parent.as_posix() != "results/packaging/migrations":
        raise ValueError("Unexpected cleanup directory")
    plan = _read(root, relative + "/plan.json")
    if (canonical_json_hash(plan) != expected_identity or plan["scope"] != "regenerable_cache_only"
            or plan["authorized"] is not False or plan["scientific_deletion_authorized"] is not False):
        raise ValueError("Cleanup preview changed")
    directory = safe_path(root, relative)
    if (directory / "receipt.json").exists():
        raise ValueError("Cleanup plan already applied; create a new preview")
    rows, dependencies, digest = _load_audit(root, safe_path(root, plan["audit"]))
    if digest != plan["audit_manifest_sha256"]:
        raise ValueError("Original audit changed")
    protected, critical = _preflight_protection(root, rows)
    if critical != plan["critical_inputs"]:
        raise ValueError("Protected preflight changed")
    protected.update(edge["target"] for edge in dependencies["edges"])
    protected.update(issue["path"] for issue in dependencies["issues"])
    protected = {str(p).replace("\\", "/").casefold() for p in protected}
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Git tracked inventory unavailable")
    tracked = {p.casefold() for p in tracked}
    original = {row["path"]: row for row in rows}
    candidates = plan["candidates"]
    if (len(candidates) != plan["files"] or len({r["path"] for r in candidates}) != len(candidates)
            or sum(r["size_bytes"] for r in candidates) != plan["bytes"]):
        raise ValueError("Incomplete cleanup plan")
    for row in candidates:
        path = row["path"]
        old = original.get(path, {})
        if (not cache_category(path) or cache_category(path) != row["category"] or path.casefold() in tracked
                or _related(path, protected) or old.get("tracked") != "False"
                or old.get("hash_state") != "verified" or old.get("sha256") != row["sha256"]
                or int(old["size_bytes"]) != row["size_bytes"] or int(old["mtime_ns"]) != row["mtime_ns"]):
            raise ValueError("Candidate no longer authorized by audit")
    directories = plan.get("directories", [])
    if len(directories) != len(set(directories)) or any(not permitted(p) or _related(p, protected | tracked) for p in directories):
        raise ValueError("Invalid residual directory plan")
    assert_idle(root)
    removed, skipped, released = 0, 0, 0
    dirs_removed, dirs_skipped = 0, 0
    state = "interrupted"
    # Exclusive creation prevents replay and preserves the precise deletion intent on interruption.
    with (directory / "journal.jsonl").open("x", encoding="utf-8") as journal:
        try:
            for i, row in enumerate(candidates):
                if i % 100 == 0:
                    assert_idle(root)
                path = row["path"]
                try:
                    target = verified_file(root, path, row["sha256"], size=row["size_bytes"],
                                           mtime=row["mtime_ns"], single_link=True)
                    journal.write(json.dumps({"path": path, "state": "intent"}) + "\n")
                    journal.flush()
                    os.fsync(journal.fileno())
                    target.unlink()
                except (OSError, ValueError) as exc:
                    skipped += 1
                    entry = {"path": path, "state": "skipped", "reason": type(exc).__name__}
                else:
                    removed += 1
                    released += row["size_bytes"]
                    entry = {"path": path, "state": "removed", "bytes": row["size_bytes"]}
                journal.write(json.dumps(entry) + "\n")
                journal.flush()
                if progress:
                    progress("delete", i + 1, len(candidates),
                             f"Eliminados {removed} | Omitidos {skipped} | {released / 1e6:.2f} MB")
            for i, path in enumerate(directories, 1):
                if i % 100 == 1:
                    assert_idle(root)
                journal.write(json.dumps({"path": path, "state": "directory_intent"}) + "\n")
                journal.flush()
                os.fsync(journal.fileno())
                try:
                    remove_empty(root, path, protected | tracked)
                except (OSError, ValueError) as exc:
                    dirs_skipped += 1
                    entry = {"path": path, "state": "directory_skipped", "reason": type(exc).__name__}
                else:
                    dirs_removed += 1
                    entry = {"path": path, "state": "directory_removed"}
                journal.write(json.dumps(entry) + "\n")
                journal.flush()
                if progress:
                    progress("directories", i, len(directories),
                             f"Directorios retirados {dirs_removed} | Omitidos {dirs_skipped}")
            state = "partial" if skipped or dirs_skipped else "complete"
        finally:
            protection = True
            try:
                for i, (path, digest) in enumerate(critical.items(), 1):
                    verified_file(root, path, digest)
                    if progress:
                        progress("verify", i, len(critical), "Integridad de entradas protegidas")
            except (OSError, ValueError):
                protection, state = False, "blocked_protected_input_changed"
            receipt = {"state": state, "plan_sha256": expected_identity, "files_removed": removed,
                       "bytes_removed": released, "files_skipped": skipped,
                       "directories_removed": dirs_removed, "directories_skipped": dirs_skipped,
                       "critical_inputs_verified": protection, "critical_input_count": len(critical),
                       "scientific_files_removed": 0, "fits": 0,
                       "finished_at_utc": datetime.now(timezone.utc).isoformat()}
            write_json(directory / "receipt.json", receipt)
    return receipt
