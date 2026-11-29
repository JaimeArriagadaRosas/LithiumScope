"""Shared, model-independent test result paths and reproducible run identity."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

from lithiumscope.results.atomic_exports import write_json

SCOPES = ("validation", "focused")
FULL_ARGS = {"-q", "-v", "-vv", "--quiet", "--verbose", "--disable-warnings",
             "--continue-on-collection-errors", "tests", "tests/", "--"}
CODE_ROOTS = ("src", "tests", "scripts", "config", "docs/integral-refactor",
              "pyproject.toml", "requirements.txt", "requirements-dev.txt", "uv.lock")


def selection_scope(args):
    if not isinstance(args, list) or any(not isinstance(x, str) for x in args):
        return "focused"
    return "validation" if all(x in FULL_ARGS or x == "--cov=lithiumscope"
                               or x.startswith("--cov-report=") for x in args) else "focused"


def profile(record):
    args = record.get("arguments", [])
    if not isinstance(args, list) or any(not isinstance(x, str) for x in args):
        args = ["unknown_selection"]
    scope = record.get("result_scope") or selection_scope(args)
    coverage = bool(record.get("coverage_requested") or "--cov=lithiumscope" in args)
    selected = [x for x in args if x not in {"-q", "-v", "-vv", "--quiet", "--verbose", "--"}
                and x != "--cov=lithiumscope" and not x.startswith("--cov-report=")]
    if scope == "validation":
        selected = []
    return json.dumps([scope, bool(record.get("preflight_requested")), coverage, selected],
                      separators=(",", ":"))


def run_directory(root, scope, run_id):
    if scope not in SCOPES or not run_id or run_id in {".", ".."} or any(
            x in run_id for x in ("/", chr(92), ":")):
        raise ValueError("Invalid test result identity")
    return Path(root) / "results" / "tests" / scope / "runs" / run_id


def read_summary(path):
    try:
        record = json.loads(path.read_text(encoding="utf-8-sig"))
        return record if isinstance(record, dict) else None
    except (OSError, ValueError):
        return None


def summaries(root, *, legacy=False):
    base = Path(root) / "results/tests"
    paths = [p for scope in SCOPES for p in (base / scope / "runs").glob("*/summary.json")]
    if legacy:
        paths.extend(base.glob("*/summary.json"))
    return sorted((p for p in paths if p.is_file() and p.resolve().is_relative_to(base.resolve())),
                  key=lambda p: p.parent.name)


def find_run(root, run_id):
    paths = [run_directory(root, scope, run_id) for scope in SCOPES]
    paths.append(Path(root) / "results/tests" / run_id)
    matches = [p for p in paths if (p / "summary.json").is_file()]
    if len(matches) != 1:
        raise ValueError("Missing or ambiguous test run")
    return matches[0]


def latest_summary(root):
    paths = [p for p in summaries(root, legacy=True) if read_summary(p) is not None]
    full = [p for p in paths if (p.parts[-4] == "validation" or
                                 selection_scope((read_summary(p) or {}).get("arguments", [])) == "validation")]
    return (full or paths)[-1] if paths else None


def pytest_passed(record):
    counts = record.get("counts") or {}
    return (record.get("pytest_exit_code", record.get("exit_code")) == 0
            and counts.get("tests", 0) > 0 and counts.get("failures") == 0 and counts.get("errors") == 0)


def full_verified(record):
    return record.get("details", {}).get("collection", {}).get("full_suite_verified") is True


def rebuild_indexes(root):
    base = Path(root) / "results/tests"
    for scope in SCOPES:
        records = []
        latest_by_profile = {}
        latest_full_pytest_passed = None
        latest_integral_passed = None
        for p in sorted((base / scope / "runs").glob("*/summary.json")):
            j = read_summary(p)
            if not j or j.get("run_id") != p.parent.name:
                continue
            key = profile(j)
            slot = latest_by_profile.setdefault(key, {"latest": None, "latest_passed": None})
            slot["latest"] = p.parent.name
            if j.get("state") == "passed" and pytest_passed(j):
                slot["latest_passed"] = p.parent.name
            if scope == "validation" and full_verified(j) and pytest_passed(j):
                latest_full_pytest_passed = p.parent.name
                if j.get("preflight_requested") and j.get("state") == "passed" and j.get("exit_code") == 0:
                    latest_integral_passed = p.parent.name
            records.append({"run_id": p.parent.name, "summary": p.relative_to(base / scope).as_posix(),
                            "state": j.get("state"), "profile": profile(j), "counts": j.get("counts"),
                            "git_commit": j.get("git_commit"), "workspace_sha256": j.get("workspace_sha256")})
        if not records and not (base / scope).exists():
            continue
        latest = records[-1]["run_id"] if records else None
        latest_passed = next((x["run_id"] for x in reversed(records) if x["state"] == "passed"), None)
        write_json(base / scope / "index.json", {"schema_version": 1, "scope": scope,
                   "latest": latest, "latest_passed": latest_passed,
                   "latest_full_pytest_passed": latest_full_pytest_passed,
                   "latest_integral_passed": latest_integral_passed,
                   "latest_by_profile": latest_by_profile, "runs": records})


def workspace_fingerprint(root):
    """Hash the actual tracked and unignored source/config bytes, not just HEAD."""
    root = Path(root).resolve()
    try:
        result = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard",
                                 "--", *CODE_ROOTS], cwd=root, check=True, capture_output=True, timeout=30)
        names = sorted(set(x for x in result.stdout.decode("utf-8").split(chr(0)) if x))
        digest = hashlib.sha256()
        for name in names:
            p = root / name
            if p.is_symlink() or not p.resolve().is_relative_to(root):
                raise ValueError("Unsafe source fingerprint path")
            digest.update(name.encode("utf-8") + b"\0")
            digest.update(hashlib.sha256(p.read_bytes()).digest() if p.is_file() else b"MISSING")
        return digest.hexdigest()
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
