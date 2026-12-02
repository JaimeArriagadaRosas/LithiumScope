"""Inventory local cache, obsolete log roots and session ownership without deletion."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path, PurePosixPath

from lithiumscope.results.packaging.review.inventory import CACHE_ROOTS, ROOTS, SKIP_ROOTS, reparse

OLD_LOG_ROOTS = ("errors", "preboot", "prediction", "training")


def _directory(root, relative):
    path = root / relative
    try:
        if reparse(path) or not path.is_dir() or not path.resolve().is_relative_to(root):
            return "unsafe_or_not_directory"
        return "nonempty" if any(path.iterdir()) else "empty"
    except FileNotFoundError:
        return "absent"
    except OSError:
        return "unreadable"


def diagnose_storage(root, rows, edges):
    """Describe directory candidates, including empty ones absent from file inventory."""
    root = Path(root).resolve()
    groups = defaultdict(list)
    for row in rows:
        parts = PurePosixPath(row["path"]).parts
        groups[parts[0]].append(row)
        if len(parts) >= 2 and parts[0] == "logs":
            groups["/".join(parts[:2])].append(row)
        if len(parts) >= 3 and parts[:2] == ("logs", "sessions"):
            groups["/".join(parts[:3])].append(row)

    def record(relative, category):
        members = groups.get(relative, [])
        state = _directory(root, relative)
        linked = sum(edge["target"] == relative or edge["target"].startswith(relative + "/")
                     for edge in edges if not edge["owner"].startswith(relative + "/"))
        markers = sum(PurePosixPath(row["path"]).name == ".active.json" for row in members)
        protected = any(row["tracked"] is not False or row["hash_state"] != "verified"
                        for row in members)
        if markers or linked or protected or state not in {"empty", "nonempty"}:
            decision = "protect_or_review"
        elif state == "empty":
            decision = "review_empty_directory"
        else:
            decision = "review_contents"
        return {"path": relative, "category": category, "state": state,
                "files": len(members), "bytes": sum(row["size_bytes"] for row in members),
                "external_links": linked, "active_markers": markers, "decision": decision}

    records = [record("logs/" + name, "obsolete_log_root") for name in OLD_LOG_ROOTS]
    records.extend(record(name, "cache_candidate") for name in CACHE_ROOTS)
    sessions = root / "logs/sessions"
    if _directory(root, "logs/sessions") == "nonempty":
        try:
            for path in sorted(sessions.iterdir()):
                if path.is_dir() or path.is_symlink():
                    records.append(record(path.relative_to(root).as_posix(), "session"))
        except OSError:
            records.append(record("logs/sessions", "session_scan_incomplete"))
    known = set(ROOTS) | set(CACHE_ROOTS) | SKIP_ROOTS | {"tests", "examples", ".github"}
    for path in sorted(root.iterdir()):
        if path.name not in known and (path.is_dir() or path.is_symlink()):
            records.append(record(path.name, "unknown_root"))
    return {"schema_version": 1, "cleanup_authorized": False,
            "excluded_roots": sorted(SKIP_ROOTS),
            "session_count": sum(row["category"] == "session" for row in records),
            "directories": records}
