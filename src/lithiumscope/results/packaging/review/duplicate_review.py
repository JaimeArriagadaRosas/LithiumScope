"""Classify exact duplicates by role, without equating identical bytes with redundancy."""
from collections import Counter, defaultdict
from pathlib import PurePosixPath


def _role(path):
    if path.startswith((".pytest_tmp/", ".test_logs/")):
        return "historical_test_temporary"
    if path.startswith((".cache/", ".pytest_cache/", ".ruff_cache/")) or "__pycache__" in PurePosixPath(path).parts:
        return "regenerable_cache"
    if path.startswith(("data/", "models/")):
        return "data_or_model"
    if path.startswith("results/"):
        return "scientific_or_validation_result"
    if path.startswith("logs/"):
        return "historical_log"
    return "source_or_other"


def review_duplicates(rows, groups, edges, issues):
    index = {r["path"]: r for r in rows}
    links = defaultdict(set)
    for edge in edges:
        links[edge["target"]].add(edge["kind"])
    bad = {r["path"] for r in issues}
    result = []
    counts, sizes = Counter(), Counter()
    for group in groups:
        paths = group["paths"].split(" | ")
        members = []
        for path in paths:
            row = index[path]
            ancestors = [p.as_posix() for p in PurePosixPath(path).parents]
            kinds = set(links[path])
            for parent in ancestors:
                kinds.update(links[parent])
            role = _role(path)
            reasons = []
            if row["tracked"] is not False:
                reasons.append("tracked_or_unknown_git")
            if row["hash_state"] != "verified" or path in bad:
                reasons.append("unverified_or_record_issue")
            if kinds - {"matching_hash"}:
                reasons.append("explicit_or_directory_reference")
            if role not in {"regenerable_cache", "historical_test_temporary"}:
                reasons.append("distinct_evidence_or_source_role")
            if role == "historical_test_temporary":
                reasons.append("requires_test_fixture_review")
            members.append({"path": path, "role": role, "link_kinds": sorted(kinds),
                            "protection_reasons": reasons, "deletion_authorized": False})
        roles = {m["role"] for m in members}
        if roles <= {"regenerable_cache"}:
            category = "cache_cleanup_only"
        elif "data_or_model" in roles:
            category = "preserve_data_model_identity"
        elif "scientific_or_validation_result" in roles:
            category = "preserve_run_identity"
        elif "historical_log" in roles or "historical_test_temporary" in roles:
            category = "review_historical_logs_or_tests"
        else:
            category = "preserve_source_or_other"
        potential = group["size_bytes"] * (group["copies"] - 1)
        counts[category] += 1
        sizes[category] += potential
        result.append({"sha256": group["sha256"], "category": category, "copies": group["copies"],
                       "theoretical_redundant_bytes": potential, "members": members})
    return {"schema_version": 1, "groups": len(result), "categories": dict(counts),
            "theoretical_bytes_by_category": dict(sizes), "authorized_delete_bytes": 0,
            "groups_review": result, "deletion_authorized": False}
