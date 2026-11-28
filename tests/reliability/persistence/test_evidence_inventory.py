import json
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


def test_packaging_diagnostic_dispatch(monkeypatch, tmp_path, capsys):
    from lithiumscope.cli import packaging_command
    from lithiumscope.results.packaging import audit
    monkeypatch.setattr(audit, "run_audit", lambda: (Path(tmp_path), {
        "state": "complete", "files": 0, "dependency_links": 0, "review_test_runs": 0}))
    packaging_command.run()
    assert "No se eliminaron" in capsys.readouterr().out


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
    from lithiumscope.cli import packaging_command
    from lithiumscope.results.packaging import audit
    from lithiumscope.cli import prompts
    import pytest

    calls = []
    monkeypatch.setattr(prompts, "choose", lambda *_: pytest.fail("Unexpected submenu"))
    monkeypatch.setattr("builtins.input", lambda *_: pytest.fail("Unexpected prompt"))
    monkeypatch.setattr(audit, "run_audit", lambda: (
        calls.append("audit") or tmp_path,
        {"state": "complete", "files": 0, "dependency_links": 0, "review_test_runs": 0},
    ))
    packaging_command.run()
    assert calls == ["audit"]
    output = capsys.readouterr().out
    assert "[ETAPA 1]" in output
    assert "No se eliminaron" in output
    assert "pendientes de implementación" in output
