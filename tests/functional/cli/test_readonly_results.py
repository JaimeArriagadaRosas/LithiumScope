from reportlab.pdfgen.canvas import Canvas
from openpyxl import Workbook

from lithiumscope.results import evidence
from lithiumscope.cli import results_command


def test_latest_evidence_rejects_invalid_and_external_files(tmp_path):
    old = tmp_path / "old"
    new = tmp_path / "new"
    old.mkdir()
    new.mkdir()
    canvas = Canvas(str(old / "report.pdf"))
    canvas.drawString(20, 20, "test")
    canvas.save()
    (new / "report.pdf").write_bytes(b"corrupt")
    assert evidence.latest_document(tmp_path, ".pdf") == old / "report.pdf"
    Workbook().save(old / "book.xlsx")
    (new / "book.xlsx").write_bytes(b"PKinvalid")
    assert evidence.latest_document(tmp_path, ".xlsx") == old / "book.xlsx"


def test_results_menu_only_routes_read_operations(monkeypatch, capsys):
    calls = []
    for name in ("_pdf", "_excel", "_models", "_eda", "_tests"):
        monkeypatch.setattr(results_command, name, lambda n=name: calls.append(n))
    for option in ("1", "2", "3", "4", "5", "0"):
        monkeypatch.setattr(results_command, "choose", lambda *_, value=option: value)
        results_command.run()
    assert calls == ["_pdf", "_excel", "_models", "_eda", "_tests"]
    assert "promover" not in capsys.readouterr().out.lower()


def test_active_model_query_does_not_create_files(tmp_path, monkeypatch):
    from lithiumscope.persistence import active_models
    monkeypatch.setattr(active_models, "ACTIVE_MODELS_PATH", tmp_path / "models" / "active_models.json")
    assert evidence.active_summary("model_1")["state"] == "N/D"
    assert list(tmp_path.iterdir()) == []


def test_latest_test_summary_ignores_invalid_json(tmp_path):
    folder = tmp_path / "run"
    folder.mkdir()
    (folder / "summary.json").write_text('{"run_id": "run", "counts": {"tests": 2}}')
    broken = tmp_path / "new"
    broken.mkdir()
    (broken / "summary.json").write_text("{")
    assert evidence.latest_record(tmp_path, "summary.json")[1]["run_id"] == "run"


def test_packaging_menu_dispatch_is_explicit(monkeypatch):
    from lithiumscope.cli.results import packaging_command
    monkeypatch.setattr(results_command, "choose", lambda *_: "6")
    calls = []
    monkeypatch.setattr(packaging_command, "run", lambda: calls.append("packaging"))
    results_command.run()
    assert calls == ["packaging"]


def test_packaging_runs_after_single_menu_selection(monkeypatch, tmp_path, capsys):
    from lithiumscope.cli.results import packaging_command
    from lithiumscope.results.packaging import audit, cache_cleanup, log_migration, log_retirement
    from lithiumscope.results.organization import fixtures, migration, verification

    choices = iter(["6"])
    monkeypatch.setattr(results_command, "choose", lambda *_: next(choices))
    monkeypatch.setattr(packaging_command, "clear_screen", lambda: None)
    calls = []

    def run_audit(*, progress):
        assert callable(progress)
        calls.append("audit")
        return tmp_path, {"state": "complete", "files": 0, "dependency_links": 0}

    def cache_plan(directory, *, progress):
        assert directory == tmp_path and callable(progress)
        calls.append("cache")
        return tmp_path, {"files": 0, "bytes": 0, "directories": [], "critical_inputs": {},
                          "skipped": {}, "categories": {}}, "identity"

    def log_plan(directory, *, progress):
        assert directory == tmp_path and callable(progress)
        calls.append("logs")
        return tmp_path, {"group_count": 0, "copy_preview_groups": 0, "copy_preview_files": 0,
                          "copy_preview_bytes": 0, "blocked_groups": 0, "fixture_review_groups": 0}

    def retirement_plan(directory, *, progress):
        assert directory == tmp_path and callable(progress)
        calls.append("retirement")
        return tmp_path, {"groups_reviewed": 0, "groups_for_manual_retirement_review": 0}, "identity"

    def fixture_plan(directory):
        assert directory == tmp_path
        calls.append("fixtures")
        return tmp_path, {"eligible_groups": 0}, "identity"

    def result_plan(directory):
        assert directory == tmp_path
        calls.append("results")
        return tmp_path, {"eligible_groups": 0}, "identity"

    def close(directory, receipts, *, progress, interrupted=False):
        assert directory == tmp_path and receipts == [] and callable(progress)
        assert interrupted is False
        calls.append("closure")
        return tmp_path, {"state": "complete", "stable_baseline_files": 0,
                          "critical_inputs_verified": 0, "critical_input_count": 0,
                          "relocated_files_verified": 0, "copied_logs_verified": 0,
                          "unexpected_changes": [], "remaining_dependencies": 0,
                          "new_unresolved_dependencies": [], "new_inventory_or_record_issues": []}

    def forbidden(*args, **kwargs):
        raise AssertionError("Empty plan must not mutate files")

    monkeypatch.setattr(audit, "run_audit", run_audit)
    monkeypatch.setattr(cache_cleanup, "plan_cache_cleanup", cache_plan)
    monkeypatch.setattr(cache_cleanup, "apply_cache_cleanup", forbidden)
    monkeypatch.setattr(log_migration, "plan_log_migration", log_plan)
    monkeypatch.setattr(log_retirement, "plan_log_retirement", retirement_plan)
    monkeypatch.setattr(fixtures, "plan_fixtures", fixture_plan)
    monkeypatch.setattr(fixtures, "archive_fixtures", forbidden)
    monkeypatch.setattr(migration, "plan_result_migration", result_plan)
    monkeypatch.setattr(verification, "verify_maintenance", close)
    assert results_command.run() is None
    assert calls == ["audit", "cache", "logs", "retirement", "fixtures", "results", "closure"]
    out = capsys.readouterr().out
    assert all(f"[ETAPA {i}]" in out for i in range(1, 6))
    assert "[BLOQUEADO]" not in out
    assert list(tmp_path.iterdir()) == []
