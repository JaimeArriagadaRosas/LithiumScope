"""Conservative recommendations; no file is authorized for deletion."""
from __future__ import annotations

from collections import defaultdict
from pathlib import PurePosixPath


def _test_run(path):
    parts = PurePosixPath(path).parts
    if len(parts) >= 6 and parts[:2] == ("results", "tests") and parts[2] in {"validation", "focused"} and parts[3] == "runs":
        return "/".join(parts[:5])
    if len(parts) >= 4 and parts[:2] == ("results", "tests") and parts[2] not in {"validation", "focused", "baseline", "historical_fixtures"}:
        return "/".join(parts[:3])
    return None


def _profile(record):
    # Full validation only; filtered or ambiguous reports are not comparable.
    args = record.get("arguments")
    if not isinstance(args, list) or any(not isinstance(arg, str) for arg in args):
        return None
    if record.get("preflight_requested") is not True:
        return None
    allowed = {"-q", "-v", "-vv", "--quiet", "--verbose", "--disable-warnings",
               "--continue-on-collection-errors", "tests", "tests/"}
    if any(arg not in allowed and arg != "--cov=lithiumscope"
           and not arg.startswith("--cov-report=") for arg in args):
        return None
    if record.get("git_identity_unchanged") is not True or not record.get("git_commit"):
        return None
    if not record.get("coverage_requested") or record.get("coverage_state") != "enabled":
        return None
    if record.get("tracked_worktree_dirty") is True or record.get("untracked_code_present") is True:
        return None
    details = record.get("details", {})
    if not isinstance(details, dict):
        return None
    collection = details.get("collection", {})
    if not isinstance(collection, dict) or collection.get("full_suite_verified") is False:
        return None
    return "full_coverage_preflight"


def classify(rows, edges, records, *, tracked_known, issues):
    groups, by_profile = defaultdict(list), defaultdict(list)
    index = {row["path"]: row for row in rows}
    for row in rows:
        run = _test_run(row["path"])
        if run:
            groups[run].append(row)
    for run in groups:
        name = run + "/summary.json"
        record = records.get(name, {})
        profile = _profile(record)
        if profile:
            by_profile[profile].append((index[name]["mtime_ns"], run, record))

    decisions = {}
    for items in by_profile.values():
        items.sort(key=lambda item: (item[0], item[1]), reverse=True)
        latest = items[0][1]
        valid = next((run for _, run, record in items if record.get("exit_code") == 0
                      and record.get("pytest_exit_code") == 0
                      and record.get("state") in {"passed", "completed", "success"}), None)
        for _, run, record in items:
            decisions[run] = ("keep_latest" if run == latest else "keep_latest_valid"
                              if run == valid else "review_superseded_test"
                              if valid is not None and record.get("state") in
                              {"passed", "completed", "success", "failed", "incomplete"}
                              else "keep_unresolved")
    linked = set()
    for edge in edges:
        run = _test_run(edge["target"] + "/_" if edge["target"] in groups else edge["target"])
        if run and _test_run(edge["owner"]) != run:
            linked.add(run)
    bad_runs = {_test_run(item["path"]) for item in issues}
    for run, members in groups.items():
        if (not tracked_known or run in linked or run in bad_runs or
                any(row["tracked"] is not False or row["hash_state"] != "verified"
                    or PurePosixPath(row["path"]).name == ".active.json" for row in members)):
            decisions[run] = "keep_protected"
    for row in rows:
        path = row["path"]
        run = _test_run(path)
        if row["tracked"] is not False or row["hash_state"] != "verified":
            decision = "keep_protected"
        elif run:
            decision = decisions.get(run, "keep_unresolved")
        elif path.startswith(("data/", "models/", "docs/", "config/", "src/", "scripts/")):
            decision = "keep_dependency_or_source"
        elif path.startswith("logs/"):
            decision = "keep_logs_pending_link_review"
        else:
            decision = "keep_scientific_or_unknown"
        row["retention"] = decision
    return [{"run_path": run, "decision": decisions.get(run, "keep_unresolved"),
             "files": len(members), "bytes": sum(row["size_bytes"] for row in members)}
            for run, members in sorted(groups.items())]


def duplicates(rows):
    groups = defaultdict(list)
    for row in rows:
        if row["hash_state"] == "verified" and row["size_bytes"] > 0:
            groups[row["sha256"]].append(row)
    return [{"sha256": digest, "size_bytes": group[0]["size_bytes"], "copies": len(group),
             "paths": " | ".join(row["path"] for row in group)}
            for digest, group in sorted(groups.items()) if len(group) > 1]
