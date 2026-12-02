import json

import pytest
from pathlib import Path

from lithiumscope.results.packaging.review.audit import run_audit
from lithiumscope.results.packaging.review.inventory import scan


def _write(root, path, value):
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(value) if isinstance(value, dict) else value, encoding="utf-8")
    return dest


def test_inventory_preserves_recovered_evidence_and_reports_missing(tmp_path):
    from lithiumscope.core.reproducibility.hashing import file_sha256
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
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret").write_text("do not scan")
    root = tmp_path / "root"
    (root / "data").mkdir(parents=True)
    import os
    import subprocess

    link = root / "data/link"
    junction = False
    try:
        link.symlink_to(outside, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(outside)],
                       check=True, capture_output=True, text=True)
        junction = True
    try:
        rows, _, _ = scan(root)
        assert [row["path"] for row in rows] == ["data/link"]
        assert rows[0]["hash_state"] == "link_skipped"
    finally:
        if junction:
            link.rmdir()
        else:
            link.unlink()
    assert (outside / "secret").read_text() == "do not scan"






def test_packaging_diagnostic_dispatch(monkeypatch, capsys):
    from lithiumscope.cli.results import packaging_command
    from lithiumscope.results.packaging.release import workflow

    calls = []
    monkeypatch.setattr(packaging_command, "clear_screen", lambda: calls.append("clear"))
    monkeypatch.setattr(workflow, "run", lambda *, preview_only: (
        calls.append(preview_only) or {"state": "preview"}))
    packaging_command.run(preview_only=True)
    assert calls == ["clear", True]
    assert "No se eliminaron" in capsys.readouterr().out


def test_retention_keeps_latest_failed_latest_valid_and_referenced_runs():
    from lithiumscope.results.packaging.review.classification import classify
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
    from lithiumscope.results.packaging.release import workflow

    monkeypatch.setattr("builtins.input", lambda *_: pytest.fail("Unexpected prompt"))
    monkeypatch.setattr(packaging_command, "clear_screen", lambda: None)
    monkeypatch.setattr(workflow, "run", lambda **kw: {"state": "complete", "directory": tmp_path})
    packaging_command.run()
    assert "[OK]" in capsys.readouterr().out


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
    from lithiumscope.results.packaging.review.classification import _profile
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
    from types import SimpleNamespace
    from lithiumscope.results.packaging.release import workflow

    calls = []
    monkeypatch.setattr(workflow, "assert_idle", lambda root: None)
    monkeypatch.setattr(workflow.selection, "select", lambda root: (
        {"model_1": {"final": {"run_id": "training_example"}}}, {}))
    monkeypatch.setattr(workflow.evidence, "build_inventory", lambda *a: SimpleNamespace(sources={}))
    monkeypatch.setattr(workflow.cleanup, "plan", lambda *a: {"items": []})
    monkeypatch.setattr(workflow.cleanup, "apply", lambda *a: (
        calls.append("cleanup") or {"state": "complete", "retired": 0}))
    monkeypatch.setattr(workflow.cleanup, "empty_residuals", lambda *a: [])
    monkeypatch.setattr(workflow, "git_head", lambda root: "abc")
    monkeypatch.setattr(workflow.archive, "build", lambda *a: (
        calls.append("archive") or {"state": "complete", "workspace_paths_verified": 0}))
    result = workflow.run(tmp_path, preview_only=preview_only)
    assert calls == ([] if preview_only else ["cleanup", "archive"])
    assert result["state"] == ("preview" if preview_only else "complete")
    if preview_only:
        assert list(tmp_path.iterdir()) == []
    else:
        assert result["directory"].parent.name == "packages"

def test_release_archive_deduplicates_and_restores(tmp_path):
    from zipfile import ZipFile
    from lithiumscope.results.packaging.release import archive

    root = tmp_path / "workspace"
    root.mkdir()
    for name in ("one.csv", "two.csv"):
        (root / name).write_bytes(b"x,y\n1,2\n")
    path = tmp_path / "package.zip"
    with ZipFile(path, "w") as z:
        entries = archive.collect(root, {"one.csv": "model_1/01_data/one.csv",
                                         "two.csv": "model_2/01_data/two.csv"}, z, {})
    assert len({e["stored_path"] for e in entries}) == 1
    assert {e["logical_path"] for e in entries} == {"model_1/01_data/one.csv", "model_2/01_data/two.csv"}
    assert archive.restore_check(path, entries)["workspace_paths_verified"] == 2


def test_release_archive_rejects_changed_frozen_input(tmp_path):
    from zipfile import ZipFile
    from lithiumscope.results.packaging.release import archive

    (tmp_path / "run.json").write_text('{"metric": 1}', encoding="utf-8")
    with ZipFile(tmp_path / "package.zip", "w") as z:
        with pytest.raises(ValueError, match="Frozen input changed"):
            archive.collect(tmp_path, {"run.json": "run.json"}, z, {"run.json": "0" * 64})


def test_release_cleanup_noop_does_not_create_retirement(tmp_path, monkeypatch):
    from lithiumscope.results.packaging.release import cleanup

    monkeypatch.setattr(cleanup, "assert_idle", lambda root: None)
    assert cleanup.apply(tmp_path, {"items": []}, tmp_path / "packaging_test")["retired"] == 0
    assert list(tmp_path.iterdir()) == []


def test_scientific_archive_excludes_general_software_validation(tmp_path):
    import json
    from zipfile import ZipFile
    from lithiumscope.results.packaging.release import archive, evidence

    run = tmp_path / "results/tests/validation/runs/example"
    run.mkdir(parents=True)
    summary = {"git_commit": "abc", "state": "passed", "exit_code": 0,
               "git_identity_unchanged": True, "tracked_worktree_dirty": False}
    (run / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
    inv = evidence.Inventory(tmp_path)
    evidence.shared_evidence(inv, {}, "abc")
    assert not inv.sources and all("software validation" not in n.lower() for n in inv.notes)
    dest = tmp_path / "package"
    dest.mkdir()
    archive.build(tmp_path, dest, inv, {}, {}, "abc")
    with ZipFile(dest / archive.ARCHIVE) as z:
        assert "docs/SELECTION.md" in z.namelist()
        assert not any(n.startswith(("software/", "decisions/", "docs/validation/")) for n in z.namelist())
    assert (run / "summary.json").is_file()
