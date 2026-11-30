import json

import pytest
from pathlib import Path

from lithiumscope.results.packaging.audit import run_audit
from lithiumscope.results.packaging.inventory import scan


def _write(root, path, value):
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(value) if isinstance(value, dict) else value, encoding="utf-8")
    return dest


def test_inventory_preserves_recovered_evidence_and_reports_missing(tmp_path):
    from lithiumscope.core.hashing import file_sha256
    original = _write(tmp_path, "results/model_1/runs/old/oof.csv", "a,b\n1,2\n")
    digest = file_sha256(original)
    _write(tmp_path, "results/model_1/runs/old/copy.csv", original.read_text())
    _write(tmp_path, "docs/restore_map.json",
           {"old.csv": {"destination": "results/model_1/runs/old/oof.csv", "sha256": digest},
            "absent.csv": {"destination": "results/model_1/runs/old/absent.csv", "sha256": digest}})
    directory, report = run_audit(tmp_path)
    assert report["duplicate_groups"] == 1
    assert report["files_deleted"] == 0
    assert report["cleanup_authorized"] is False
    assert original.read_text() == "a,b\n1,2\n"
    deps = json.loads((directory / "dependencies.json").read_text())
    assert any(edge["kind"] == "historical_recovery" and edge["status"] == "verified"
               for edge in deps["edges"])
    assert "absent.csv" in (directory / "missing_artifacts.csv").read_text()
    assert json.loads((directory / "cleanup_plan.json").read_text())["delete"] == []
    assert set(report["outputs"]) == {p.name for p in directory.iterdir()} - {"manifest.json"}
    next_rows, _, _ = scan(tmp_path)
    assert not any(row["path"].startswith("results/packaging/audits/") for row in next_rows)


def test_hash_limit_never_claims_duplicate_or_deletion(tmp_path):
    _write(tmp_path, "data/raw/a.csv", "abcdef")
    _write(tmp_path, "data/raw/b.csv", "abcdef")
    directory, report = run_audit(tmp_path, max_hash_bytes=2)
    assert report["hash_states"]["size_limit"] == 2
    assert report["duplicate_groups"] == 0
    assert report["state"] == "partial"
    assert "keep_protected" in (directory / "inventory.csv").read_text()


def test_external_link_not_followed(tmp_path):
    import pytest
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret").write_text("do not scan")
    root = tmp_path / "root"
    (root / "data").mkdir(parents=True)
    try:
        (root / "data/link").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Symlink creation not permitted")
    rows, _, _ = scan(root)
    assert [row["path"] for row in rows] == ["data/link"]
    assert rows[0]["hash_state"] == "link_skipped"


def _forbid_historical(monkeypatch):
    from lithiumscope.results.packaging import log_migration, log_copy, log_retirement
    from lithiumscope.results.organization import fixtures, migration, relocation
    def forbidden(*args, **kwargs):
        pytest.fail("Historical maintenance must not run")
    for module, name in ((log_migration, "plan_log_migration"), (log_copy, "apply_log_copy"),
                         (log_retirement, "plan_log_retirement"), (log_retirement, "apply_log_retirement"),
                         (fixtures, "plan_fixtures"), (fixtures, "archive_fixtures"),
                         (migration, "plan_result_migration"), (relocation, "apply_result_migration")):
        monkeypatch.setattr(module, name, forbidden)
    return forbidden


def _empty_maintenance(monkeypatch, tmp_path, calls, preview):
    from lithiumscope.cli.results import packaging_command
    from lithiumscope.results.packaging import audit, cache_cleanup, operational_repair, operational_retention
    from lithiumscope.results.organization import verification
    forbidden = _forbid_historical(monkeypatch)
    monkeypatch.setattr(audit, "run_audit", lambda **kwargs: (
        calls.append("audit") or tmp_path, {"state": "complete", "files": 0, "dependency_links": 0}))
    monkeypatch.setattr(cache_cleanup, "plan_cache_cleanup", lambda *a, **k: (
        tmp_path, {"files": 0, "directories": [], "bytes": 0, "critical_inputs": {},
                   "skipped": {}, "categories": {}}, "test"))
    monkeypatch.setattr(cache_cleanup, "apply_cache_cleanup", forbidden)
    monkeypatch.setattr(packaging_command, "clear_screen", lambda: calls.append("clear"))
    def repair(directory, *, preview_only, progress):
        assert directory == tmp_path and preview_only is preview and callable(progress)
        calls.append("repair")
        return {"state": "preview" if preview else "complete", "selected": {},
                "reports": {}, "directory": tmp_path}
    def compact(directory, selected, *, reports):
        assert not preview and directory == tmp_path and selected == {} and reports == {}
        calls.append("compact")
        return None, {"state": "complete", "removed": 0, "generated": 0}
    def close(directory, receipts, *, progress, interrupted=False):
        assert directory == tmp_path and receipts == [] and not interrupted
        calls.append("closure")
        return tmp_path, {"state": "complete", "stable_baseline_files": 0,
                          "critical_inputs_verified": 0, "critical_input_count": 0,
                          "relocated_files_verified": 0, "copied_logs_verified": 0,
                          "unexpected_changes": [], "remaining_dependencies": 0,
                          "new_unresolved_dependencies": [], "new_inventory_or_record_issues": []}
    monkeypatch.setattr(operational_repair, "refresh_operational_views", repair)
    monkeypatch.setattr(operational_retention, "compact_operational", forbidden if preview else compact)
    monkeypatch.setattr(verification, "verify_maintenance", close)


def test_packaging_diagnostic_dispatch(monkeypatch, tmp_path, capsys):
    from lithiumscope.cli.results import packaging_command
    calls = []
    _empty_maintenance(monkeypatch, tmp_path, calls, True)
    packaging_command.run(preview_only=True)
    output = capsys.readouterr().out
    assert calls == ["clear", "audit", "repair", "closure"]
    assert "No se eliminaron" in output and "[ETAPA 5]" in output
    assert "[BLOQUEADO]" not in output


def test_retention_keeps_latest_failed_latest_valid_and_referenced_runs():
    from lithiumscope.results.packaging.classification import classify
    rows, records = [], {}
    for number, state in enumerate(("passed", "passed", "passed", "failed"), 1):
        path = f"results/tests/run{number}/summary.json"
        rows.append({"path": path, "mtime_ns": number, "size_bytes": 1,
                     "tracked": False, "hash_state": "verified"})
        records[path] = {"arguments": ["-q", "--cov=lithiumscope"],
                         "preflight_requested": True, "git_identity_unchanged": True,
                         "git_commit": str(number), "coverage_requested": True,
                         "coverage_state": "enabled", "state": state,
                         "exit_code": 0 if state == "passed" else 1,
                         "pytest_exit_code": 0 if state == "passed" else 1}
    edges = [{"owner": "docs/state.json", "target": "results/tests/run2"}]
    result = classify(rows, edges, records, tracked_known=True, issues=[])
    assert {item["run_path"]: item["decision"] for item in result} == {
        "results/tests/run1": "review_superseded_test",
        "results/tests/run2": "keep_protected",
        "results/tests/run3": "keep_latest_valid",
        "results/tests/run4": "keep_latest",
    }


def test_hash_conflict_is_not_a_verified_historical_reference(tmp_path):
    _write(tmp_path, "results/generalization/old/manifest.json", {"state": "complete"})
    _write(tmp_path, "docs/restore_map.json", {
        "manifest.json": {"destination": "results/generalization/old/manifest.json",
                          "sha256": "0" * 64}})
    directory, _ = run_audit(tmp_path)
    assert "hash_mismatch" in (directory / "missing_artifacts.csv").read_text()


def test_packaging_flow_has_no_submenu(monkeypatch, tmp_path, capsys):
    from lithiumscope.cli.results import packaging_command
    from lithiumscope.cli import prompts
    calls = []
    monkeypatch.setattr(prompts, "choose", lambda *_: pytest.fail("Unexpected submenu"))
    monkeypatch.setattr("builtins.input", lambda *_: pytest.fail("Unexpected prompt"))
    _empty_maintenance(monkeypatch, tmp_path, calls, False)
    packaging_command.run()
    assert calls == ["clear", "audit", "repair", "compact", "closure"]
    output = capsys.readouterr().out
    assert "No se eliminaron" in output
    assert all(f"[ETAPA {i}]" in output for i in range(1, 6))
    assert "[BLOQUEADO]" not in output


def test_storage_diagnosis_includes_unknown_roots_caches_and_empty_logs(tmp_path):
    _write(tmp_path, "%DST%/results/recovered.csv", "x")
    _write(tmp_path, ".pytest_cache/cache.txt", "cache")
    _write(tmp_path, ".test_logs/pid_1/session.log", "log")
    _write(tmp_path, ".venv/private.txt", "excluded")
    (tmp_path / "logs/errors").mkdir(parents=True)
    (tmp_path / "logs/sessions/empty_session").mkdir(parents=True)
    _write(tmp_path, "logs/sessions/active_session/.active.json", "{}")
    output, report = run_audit(tmp_path)
    inventory = (output / "inventory.csv").read_text()
    assert "%DST%/results/recovered.csv" in inventory
    assert ".test_logs/pid_1/session.log" in inventory
    assert ".pytest_cache/cache.txt" in inventory
    assert ".venv/private.txt" not in inventory
    storage = json.loads((output / "storage_diagnosis.json").read_text())
    directories = {row["path"]: row for row in storage["directories"]}
    assert directories["logs/errors"]["state"] == "empty"
    assert directories["%DST%"]["category"] == "unknown_root"
    assert directories["logs/sessions/active_session"]["active_markers"] == 1
    assert report["log_sessions"] == 2
    assert storage["cleanup_authorized"] is False
    assert (tmp_path / "logs/errors").is_dir()


def test_cache_defaults_respect_explicit_environment(monkeypatch, tmp_path):
    import os
    import sys
    from lithiumscope.runtime.cache_manager import configure_runtime_cache
    monkeypatch.setattr(sys, 'pycache_prefix', None)
    monkeypatch.setenv('PYTHONPYCACHEPREFIX', 'temporary-test-value')
    monkeypatch.delenv('PYTHONPYCACHEPREFIX')
    monkeypatch.setenv('MPLCONFIGDIR', 'external-config')
    monkeypatch.setenv('RUFF_CACHE_DIR', 'temporary-test-value')
    monkeypatch.delenv('RUFF_CACHE_DIR')
    configure_runtime_cache(tmp_path)
    assert sys.pycache_prefix == str(tmp_path / 'python')
    assert os.environ['MPLCONFIGDIR'] == 'external-config'
    assert os.environ['RUFF_CACHE_DIR'] == str(tmp_path / 'ruff')


def test_full_menu_validation_profile_is_recognized():
    from lithiumscope.results.packaging.classification import _profile
    record = {"arguments": ["-q", "--continue-on-collection-errors", "tests",
                            "--cov=lithiumscope", "--cov-report=xml:results/tests/run/coverage.xml",
                            "--cov-report=term-missing"],
              "preflight_requested": True, "coverage_requested": True, "coverage_state": "enabled",
              "git_identity_unchanged": True, "git_commit": "commit",
              "details": {"collection": {"full_suite_verified": True}}}
    assert _profile(record) == "full_coverage_preflight"
    assert _profile({**record, "arguments": ["-q", "tests/functional/cli"]}) is None
    assert _profile({**record, "details": {"collection": {"full_suite_verified": False}}}) is None


def test_cli_reference_inventory_finds_imports_relative_paths_and_entrypoints(tmp_path):
    _write(tmp_path, "src/lithiumscope/cli/prompts.py", "def choose(): pass\n")
    _write(tmp_path, "src/lithiumscope/cli/menu.py", "from . import prompts\n")
    _write(tmp_path, "tests/functional/probe.py", "from lithiumscope.cli import (\n    prompts,\n)\n")
    _write(tmp_path, "pyproject.toml", '[project.scripts]\nprobe = "lithiumscope.cli.menu:main"\n')
    output, _ = run_audit(tmp_path)
    evidence = json.loads((output / "cli_references.json").read_text())
    assert evidence["relocation_authorized"] is False
    assert {"prompts", "menu"} <= set(evidence["modules"])
    found = {(item["path"], item["module"]) for item in evidence["findings"]}
    assert ("src/lithiumscope/cli/menu.py", "prompts") in found
    assert ("tests/functional/probe.py", "prompts") in found
    assert ("pyproject.toml", "menu") in found


def test_inventory_includes_operational_root_files(tmp_path):
    _write(tmp_path, "main.py", "print(1)")
    _write(tmp_path, "pyproject.toml", "[project]\nname = 'test'")
    _write(tmp_path, "launch.ps1", "python main.py")
    _write(tmp_path, ".env", "EXAMPLE=local")
    rows, _, _ = scan(tmp_path)
    assert {row["path"] for row in rows} == {"main.py", "pyproject.toml", "launch.ps1"}


@pytest.mark.parametrize("preview_only", [False, True])
def test_maintenance_automatic_conservative_policy(monkeypatch, tmp_path, preview_only):
    from lithiumscope.cli.results import packaging_command
    from lithiumscope.results.packaging import audit, cache_cleanup
    from lithiumscope.results.organization import verification

    calls = []
    def forbidden(*args, **kwargs):
        pytest.fail("Prompt or reserved mutation executed")

    def apply(kind):
        def operation(*args, **kwargs):
            calls.append(kind)
            return {"state": "complete"}
        return operation

    monkeypatch.setattr("builtins.input", forbidden)
    monkeypatch.setattr(audit, "run_audit", lambda **kw: (tmp_path, {}))
    monkeypatch.setattr(cache_cleanup, "plan_cache_cleanup",
                        lambda *a, **kw: (tmp_path, {"files": 1, "directories": []}, "id"))
    monkeypatch.setattr(cache_cleanup, "apply_cache_cleanup", apply("cache"))
    _forbid_historical(monkeypatch)
    from lithiumscope.results.packaging import operational_repair, operational_retention
    selected = {"model_1/training/latest": {"run_id": "training_example"}}
    reports = {"model_1/training/latest": {"state": "complete", "omissions": []}}
    def repair(directory, *, preview_only=False, progress):
        assert directory == tmp_path and callable(progress)
        calls.append("preview" if preview_only else "repair")
        return {"state": "preview" if preview_only else "complete", "selected": selected,
                "reports": reports, "directory": tmp_path}
    def compact(directory, selection, *, reports):
        assert directory == tmp_path and selection == selected
        assert reports["model_1/training/latest"]["state"] == "complete"
        calls.append("compact")
        return tmp_path, {"state": "complete", "removed": 2, "generated": 1}
    monkeypatch.setattr(operational_repair, "refresh_operational_views", repair)
    monkeypatch.setattr(operational_retention, "compact_operational", forbidden if preview_only else compact)
    from lithiumscope.cli.results import packaging_display
    for name in ("audit_summary", "plan_summary", "receipt_summary"):
        monkeypatch.setattr(packaging_command, name, lambda *a: None)
    for name in ("migration_summary", "copy_summary", "closure_summary"):
        monkeypatch.setattr(packaging_display, name, lambda *a: None)
    def close(audit_path, receipts, **kwargs):
        assert kwargs.get("interrupted", False) is False
        assert [kind for kind, _ in receipts] == ([] if preview_only else ["cache", "operational"])
        calls.append("closure")
        return tmp_path, {"state": "complete"}
    monkeypatch.setattr(verification, "verify_maintenance", close)
    packaging_command.run(preview_only=preview_only)
    assert calls == (["preview", "closure"] if preview_only else ["cache", "repair", "compact", "repair", "closure"])
