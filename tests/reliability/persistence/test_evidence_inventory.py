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
    monkeypatch.setattr(packaging_command, "choose", lambda *_: "1")
    monkeypatch.setattr(audit, "run_audit", lambda: (Path(tmp_path), {
        "state": "complete", "files": 0, "dependency_links": 0, "review_test_runs": 0}))
    packaging_command.run()
    assert "No se eliminaron" in capsys.readouterr().out
