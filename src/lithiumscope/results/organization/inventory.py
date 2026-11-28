"""Classify complete result groups without moving frozen or referenced artifacts."""
from collections import Counter, defaultdict
from pathlib import PurePosixPath

from lithiumscope.results.organization.layout import classify_result


def _under(path, prefix):
    return path == prefix or path.startswith(prefix + "/")


def _related(left, right):
    return _under(left, right) or _under(right, left)


def organize_inventory(rows, edges, issues):
    groups = {}
    for row in rows:
        path = row["path"]
        if not path.startswith("results/") or len(PurePosixPath(path).parts) < 3:
            continue
        logical, physical, category, disposition = classify_result(path)
        group = groups.setdefault(physical, {"physical_path": physical, "logical_path": logical,
                                              "category": category, "layout": disposition, "files": []})
        group["files"].append(row)
    owners = defaultdict(set)
    for physical, group in groups.items():
        owners[group["logical_path"]].add(physical)
    result = []
    for physical, group in sorted(groups.items()):
        members = group.pop("files")
        links = [e for e in edges if _related(e["target"], physical) and not _under(e["owner"], physical)]
        blockers = []
        if any(row["tracked"] is not False for row in members):
            blockers.append("tracked_or_unknown")
        if any(row["hash_state"] != "verified" for row in members):
            blockers.append("unverified")
        if any(_related(i["path"], physical) for i in issues):
            blockers.append("record_issue")
        if links:
            blockers.append("external_dependencies")
        if len(owners[group["logical_path"]]) != 1:
            blockers.append("logical_collision")
        if group["layout"] != "canonical":
            blockers.append("historical_or_unknown_contract")
        state = ("preserve_canonical" if group["layout"] == "canonical" else "catalog_only")
        result.append({**group, "files": len(members), "bytes": sum(r["size_bytes"] for r in members),
                       "external_links": len(links), "blockers": blockers, "decision": state,
                       "physical_move_authorized": False})
    counts = Counter(g["layout"] for g in result)
    return {"schema_version": 1, "scope": "logical_results_catalog_no_relocation",
            "groups": result, "group_count": len(result), "layout_counts": dict(counts),
            "files": sum(g["files"] for g in result), "bytes": sum(g["bytes"] for g in result),
            "physical_move_authorized": False, "files_moved": 0,
            "limitations": "Logical locations are not aliases or runtime paths. Dynamic consumers require review."}
