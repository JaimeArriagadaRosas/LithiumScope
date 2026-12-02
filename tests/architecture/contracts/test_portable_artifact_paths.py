"""A checkout's location must not become a persisted dependency."""
from pathlib import Path

import pytest

from lithiumscope.core.paths import project_relative_path, resolve_artifact_path


def test_artifact_references_survive_relocation(tmp_path):
    first = tmp_path / "first clone"
    second = tmp_path / "second clone"
    first.mkdir()
    second.mkdir()
    relative = "results/model_1/runs/run.json"
    assert project_relative_path(first / relative, first) == relative
    assert resolve_artifact_path(relative, second) == second / relative


@pytest.mark.parametrize("reference", ["../private.txt", "D:/Private/a", "C:\\Private\\a", "/home/person/file"])
def test_resolver_rejects_nonportable_references(tmp_path, reference):
    with pytest.raises(ValueError):
        resolve_artifact_path(reference, tmp_path)


def test_source_rejects_external_paths(tmp_path):
    root = tmp_path / "clone"
    root.mkdir()
    with pytest.raises(ValueError):
        project_relative_path(tmp_path / "external.csv", root)


@pytest.mark.parametrize("value, kind", [
    ("C:/Private/a", "windows_absolute"),
    ("D:\\other\\folder", "windows_absolute"),
    ("E:/", "windows_absolute"),
    ("/home/person/file", "posix_local"),
    ("/Users/person/file", "posix_local"),
    ("\\\\server\\share\\folder", "unc"),
    ("file:///home/person/file", "file_uri"),
])
def test_static_portability_detects_operational_literals(value, kind):
    from lithiumscope.tools.inspection.portability import scan_text

    rows = scan_text("src/example.py", "path = " + repr(value))
    assert rows == [{"path": "src/example.py", "line": 1, "kind": kind,
                     "scope": "operational", "context": "literal", "severity": "error"}]
    assert value not in str(rows)


def test_dynamic_paths_urls_and_ambiguous_references():
    from lithiumscope.tools.inspection.portability import scan_text

    source = (
        'from pathlib import Path\n'
        'path = Path.home() / "results"\n'
        'url = "https://example.org/home/user"\n'
        'path = f"{path}/results/model"\n'
        'endpoint = "/api/v1"\n'
        '# Example: D:/synthetic/example\n'
    )
    rows = scan_text("src/example.py", source)
    assert {row["line"]: row["severity"] for row in rows} == {5: "warning", 6: "warning"}
    assert scan_text("config/app.yaml", "path: results/model_1\nurl: https://example.org/foo") == []


def test_tracked_portability_report_covers_scopes_and_does_not_touch_files(tmp_path):
    import json
    import subprocess

    from lithiumscope.tools.inspection.portability import audit_repository

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    files = {
        "src/example.py": 'path = "D:/private/operational.csv"\n',
        "scripts/example.ps1": '$path = "C:/private/input.csv"\n',
        "config/app.yaml": 'path: /home/person/file\n',
        "tests/test_example.py": 'value = "C:/synthetic/input.csv"\n',
        "docs/history.md": 'Previous path: D:/historical/input.csv\n',
        "results/old.json": '{"path": "D:/historical/input.csv"}',
        ".gitignore": "/results/private/\n",
    }
    for name, content in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    (tmp_path / "binary.bin").write_bytes(b"\0\xff")
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    (tmp_path / "untracked.py").write_text('path = "F:/not/tracked"', encoding="utf-8")
    report = audit_repository(tmp_path)
    assert report["state"] == "ERROR"
    assert report["tracked_files"] == 8 and report["text_files"] == 7
    assert report["coverage"]["binary"] == 1
    assert {row["path"] for row in report["findings"] if row["severity"] == "error"} == {
        "src/example.py", "scripts/example.ps1", "config/app.yaml"}
    assert {row["scope"] for row in report["findings"] if row["severity"] == "warning"} == {"documentation"}
    assert {row["scope"] for row in report["findings"] if row["severity"] == "info"} == {
        "test_review", "historical_or_data", "pattern_review"}
    assert report["informational"] == 3 and report["warnings"] == 1
    assert "private/operational.csv" not in json.dumps(report)
    assert all((tmp_path / name).read_text(encoding="utf-8") == content for name, content in files.items())


def test_unreadable_tracked_operational_text_blocks_clean_report(tmp_path):
    import subprocess

    from lithiumscope.tools.inspection.portability import audit_repository

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    path = tmp_path / "setup.py"
    path.write_bytes(b"\xff\xfe\xff")
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    report = audit_repository(tmp_path)
    assert report["state"] == "ERROR"
    assert report["incomplete"][0]["path"] == "setup.py"
    assert report["incomplete"][0]["state"] == "decode_error"
