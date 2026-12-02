import json
from zipfile import ZipFile

from lithiumscope.results.packaging.review.audit import run_audit
from lithiumscope.results.packaging.review.privacy_audit import inspect_text, inspect_file


def test_detect_windows_unix_uri_and_credentials_without_values():
    text = r'{"path":"D:\\Private\\clone\\run.json","hostname":"test-host","token_path":"/home/person/a","url":"file:///tmp/file"}'
    results = inspect_text(text)
    kinds = {item["kind"] for item in results}
    assert {"windows_absolute", "unix_local_path", "file_uri", "private_identity_field"} <= kinds
    assert "Private" not in str(results) and "test-host" not in str(results)


def test_archive_screen_and_opaque_status(tmp_path):
    archive = tmp_path / "report.xlsx"
    with ZipFile(archive, "w") as bundle:
        bundle.writestr("xl/sharedStrings.xml", "<t>C:/Private/file.csv</t>")
    hits, state = inspect_file(archive)
    assert state == "screened_text_archive"
    assert any(item["kind"] == "windows_absolute" for item in hits)
    model = tmp_path / "model.joblib"
    model.write_bytes(b"opaque")
    assert inspect_file(model) == ([], "opaque_not_screened")


def test_inventory_never_exports_matched_content(tmp_path):
    original = tmp_path / "logs" / "console.log"
    original.parent.mkdir()
    original.write_text("run at C:/Private/example/project", encoding="utf-8")
    output, report = run_audit(tmp_path)
    assert report["privacy_files_with_findings"] == 1
    assert "windows_absolute" in (output / "privacy_findings.csv").read_text()
    assert "C:/Private" not in (output / "privacy_findings.csv").read_text()
    assert json.loads((output / "privacy_summary.json").read_text())["publication_authorized"] is False
    assert original.read_text() == "run at C:/Private/example/project"


def test_source_literals_are_included_in_inventory(tmp_path):
    file = tmp_path / "src/lithiumscope/example.py"
    file.parent.mkdir(parents=True)
    file.write_text('DATA = "D:/Private/clone/data.csv"\n', encoding="utf-8")
    output, report = run_audit(tmp_path)
    assert report["privacy_source_files_with_findings"] == 1
    assert "src/lithiumscope/example.py" in (output / "privacy_findings.csv").read_text()


def test_root_launch_script_is_screened_as_source(tmp_path):
    file = tmp_path / "launch.ps1"
    file.write_text('python D:/Private/clone/main.py\n', encoding="utf-8")
    output, report = run_audit(tmp_path)
    assert report["privacy_source_files_with_findings"] == 1
    findings = (output / "privacy_findings.csv").read_text()
    assert "launch.ps1" in findings
    assert "D:/Private" not in findings
