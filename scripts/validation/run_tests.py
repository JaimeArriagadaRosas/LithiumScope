"""Run pytest with isolated temporary files and persistent execution evidence."""
from __future__ import annotations

import datetime as dt
import json
import importlib.util
import importlib.metadata
import platform
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET


if __package__:
    from .test_reporting.log_layout import validation_operation
    from .test_reporting.architecture import audit
    from .test_reporting.evidence import collection_evidence, criterion_evidence, write_json, write_report, write_workbook
    from .pytest_console import monitor, print_summary, report_details
    from .software_checks import run_preflight, artifact_snapshot, compare_artifacts, validation_outcome
else:
    from test_reporting.log_layout import validation_operation
    from test_reporting.architecture import audit
    from test_reporting.evidence import collection_evidence, criterion_evidence, write_json, write_report, write_workbook
    from pytest_console import monitor, print_summary, report_details
    from software_checks import run_preflight, artifact_snapshot, compare_artifacts, validation_outcome


ROOT = Path(__file__).resolve().parents[2]

# Direct script execution and module execution use the same local source contract.
sys.path.insert(0, str(ROOT / "src"))
from lithiumscope.results.validation_storage import run_directory, selection_scope, workspace_fingerprint  # noqa: E402


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def new_id() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex


def junit_counts(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        root = ET.parse(path).getroot()
        suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
        if not suites:
            return {}
        return {key: sum(int(s.get(key, "0")) for s in suites)
                for key in ("tests", "failures", "errors", "skipped")}
    except (ET.ParseError, OSError, ValueError):
        return {}


def git_identity() -> dict:
    try:
        def git(*args):
            return subprocess.run(["git", *args], cwd=ROOT, check=True,
                                  capture_output=True, text=True, timeout=30).stdout.strip()
        return {"git_commit": git("rev-parse", "HEAD"),
                "git_branch": git("branch", "--show-current"),
                "workspace_sha256": workspace_fingerprint(ROOT),
                "tracked_worktree_dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
                "untracked_code_present": bool(git("ls-files", "--others", "--exclude-standard",
                                                    "--", "src", "tests", "scripts", "config"))}
    except (OSError, subprocess.SubprocessError):
        return {"git_commit": None, "git_branch": None, "tracked_worktree_dirty": None, "untracked_code_present": None}


def execution_environment() -> dict:
    packages = {}
    for name in ("pytest", "pytest-cov", "coverage", "ruff", "numpy", "pandas",
                 "scikit-learn", "optuna", "catboost", "xgboost", "torch", "joblib", "rasterio"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    return {"python": platform.python_version(), "system": platform.system(),
            "machine": platform.machine(), "packages": packages}


def coverage_mode(requested: bool) -> str:
    if not requested:
        return "not_requested"
    return "enabled" if importlib.util.find_spec("pytest_cov") is not None else "missing_pytest_cov"


def run(args: list[str]) -> int:
    json_output = "--json" in args
    args = [arg for arg in args if arg != "--json"]
    preflight_requested = "--preflight" in args
    args = [arg for arg in args if arg != "--preflight"]
    coverage_requested = "--coverage" in args
    mode = coverage_mode(coverage_requested)
    coverage = mode == "enabled"
    args = [arg for arg in args if arg != "--coverage"]
    if args and args[0] == "--":
        args = args[1:]
    run_id = new_id()
    session_root = ROOT / "logs" / "sessions"
    inherited = os.environ.get("LITHIUMSCOPE_SESSION_DIR")
    parent = Path(inherited).resolve() if inherited else session_root / new_id()
    if parent.parent != session_root.resolve() or parent.is_symlink():
        raise ValueError("Inherited test session must stay directly under logs/sessions")
    scope = selection_scope(args)
    with validation_operation(ROOT, parent, run_id, standalone=not inherited, scope=scope) as logs:
        code = _run_validation(args, json_output=json_output, preflight_requested=preflight_requested,
                               coverage_requested=coverage_requested, mode=mode, coverage=coverage,
                               run_id=run_id, parent=parent, logs=logs, scope=scope)
    try:
        from lithiumscope.results.validation_retention import maintain
        maintain(ROOT, current_run=run_id)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Test result maintenance deferred: {exc}", file=sys.stderr)
    return code


def _run_validation(args, *, json_output, preflight_requested, coverage_requested,
                    mode, coverage, run_id, parent, logs, scope):
    session_id = parent.name
    results = run_directory(ROOT, scope, run_id)
    results.mkdir(parents=True, exist_ok=False)
    events = logs / "events.jsonl"
    report = results / "junit.xml"
    progress_file = logs / "progress.jsonl"
    env = os.environ.copy()
    # Checkout resolution must not inherit an old workspace override.
    env.pop("LITHIUMSCOPE_HOME", None)
    env.pop("PYTHONPATH", None)
    env.pop("LITHIUMSCOPE_LOG_DIR", None)
    env.pop("PYTEST_ADDOPTS", None)
    env["PYTHONIOENCODING"] = "utf-8"
    env["LITHIUMSCOPE_DISABLE_AUTO_INSTALL"] = "1"
    env["LITHIUMSCOPE_TEST_SESSION_ID"] = session_id
    env["LITHIUMSCOPE_PYTEST_PROGRESS"] = str(progress_file)
    env["LITHIUMSCOPE_SESSION_DIR"] = str(parent)
    cache = ROOT / ".cache"
    env["PYTHONPYCACHEPREFIX"] = str(cache / "python")
    env["MPLCONFIGDIR"] = str(cache / "matplotlib")
    env["RUFF_CACHE_DIR"] = str(cache / "ruff")
    if coverage:
        env["COVERAGE_FILE"] = str(results / ".coverage")
        args += ["--cov=lithiumscope", f"--cov-report=xml:{(results / 'coverage.xml').relative_to(ROOT).as_posix()}", "--cov-report=term-missing"]
    identity = {"session_id": session_id, "run_id": run_id, "operation": "pytest"}
    before = git_identity()
    start = time.monotonic()

    def event(state: str, **details: object) -> None:
        with events.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({**identity, "timestamp": utc_now(),
                                     "state": state, **details}) + "\n")

    code = 1
    error = None
    checks = {}
    protected_before = None
    event("started", arguments=args, coverage_state=mode)
    if mode == "missing_pytest_cov":
        event("warning", reason="pytest_cov_missing; running regression without coverage")
    try:
        if preflight_requested:
            protected_before = artifact_snapshot(ROOT, logs, env, "before")
            checks = run_preflight(ROOT, logs, env, show=not json_output)
            architecture = audit(ROOT)
            write_json(results / "architecture.json", architecture)
            checks["test_architecture"] = {"state": architecture["state"],
                "scope": architecture["scope"], "modules": architecture["modules"],
                "log": (results / "architecture.json").relative_to(ROOT).as_posix()}
            if not json_output:
                print(f"  [{architecture['state']}] Arquitectura de tests: {architecture['modules']} módulos", flush=True)
            event("preflight_finished", checks=checks)
        temporary_root = cache / "pytest" / "temporary"
        temporary_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="pytest-", dir=temporary_root) as tmp:
            command = [sys.executable, "-m", "pytest", "-p", "scripts.validation.pytest_progress", *args,
                       "--basetemp", tmp, "--junitxml", str(report)]
            code = monitor(command, cwd=ROOT, env=env, log=logs / "operation.log",
                           progress_file=progress_file, show=not json_output)
    except KeyboardInterrupt:
        code = 130
        error = "KeyboardInterrupt"
    except OSError as exc:
        error = str(exc)
    pytest_code = code
    if protected_before is not None:
        checks["protected_artifacts"] = compare_artifacts(
            protected_before, artifact_snapshot(ROOT, logs, env, "after"))
    after = git_identity()
    details = report_details(report, results / "coverage.xml", root=ROOT)
    cases = details.pop("cases")
    counts = junit_counts(report)
    clean = before == after and before["git_commit"] is not None and before.get("workspace_sha256") is not None and before["tracked_worktree_dirty"] is False and before["untracked_code_present"] is False
    collection = collection_evidence(ROOT, progress_file, cases,
        junit_state=details["junit_state"], require_full=preflight_requested)
    details["collection"] = collection
    protected_ok = not preflight_requested or checks.get("protected_artifacts", {}).get("state") == "OK"
    criteria = criterion_evidence(ROOT, cases, trusted=clean and pytest_code in (0, 1)
                                  and protected_ok and collection["full_suite_verified"])
    criteria.update(run_id=run_id, git_commit=before["git_commit"])
    write_json(results / "criterion_evidence.json", criteria)
    details["criterion_summary"] = {"state": criteria["state"], "summary": criteria["summary"],
                                    "by_family": criteria["by_family"]}
    if preflight_requested:
        if criteria["state"] == "ERROR":
            checks["criterion_catalog"] = {"state": "ERROR", "scope": criteria.get("reason", "")}
        state, code = validation_outcome(pytest_code, checks, details,
            coverage_requested=coverage_requested, clean=clean, counts=counts)
    else:
        state = "passed" if code == 0 else "cancelled" if code == 130 else "failed"
    summary = {**identity, **before, "result_scope": scope, "git_identity_after": after,
               "git_identity_unchanged": before == after and before["git_commit"] is not None,
               "state": state, "exit_code": code,
               "duration_seconds": round(time.monotonic() - start, 3),
               "counts": counts, "error": error, "pytest_exit_code": pytest_code,
               "preflight_requested": preflight_requested, "checks": checks,
               "coverage_requested": coverage_requested, "coverage_state": mode,
               "log": (logs / "operation.log").relative_to(ROOT).as_posix(),
               "arguments": args, "environment": execution_environment(),
               "progress_log": progress_file.relative_to(ROOT).as_posix(),
               "details": details}
    try:
        write_report(results / "verification_report.md", summary, criteria)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        summary["report_error"] = type(exc).__name__
        if preflight_requested and code == 0:
            state, code = "incomplete", 10
            summary.update(state=state, exit_code=code)
    try:
        write_workbook(results / "validation_report.xlsx", summary, criteria, cases)
        summary["excel_report"] = "validation_report.xlsx"
    except (ImportError, OSError, ValueError, TypeError, KeyError) as exc:
        summary["excel_report_error"] = f"{type(exc).__name__}: {exc}"
        print(f"Excel report unavailable: {exc}", file=sys.stderr)
    write_json(results / "summary.json", summary)
    event(state, exit_code=code, duration_seconds=summary["duration_seconds"], error=error)
    if json_output:
        print(json.dumps(summary, indent=2))
    else:
        print_summary(summary, results.relative_to(ROOT))
    return code


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments and arguments[0] == "--":
        arguments = arguments[1:]
    raise SystemExit(run(arguments or ["-q"]))
