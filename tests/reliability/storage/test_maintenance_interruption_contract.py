"""Regression contracts for maintenance interruption and historical staging."""
import json
from hashlib import sha256

import pytest

from lithiumscope.cli.results.packaging_command import _require_complete
from lithiumscope.results.packaging.history.historical_portability import prepare_history
from lithiumscope.results.packaging.history.history_reconciliation import reconcile_history


@pytest.mark.parametrize("receipt", [{}, {"state": "partial"}, {"state": "interrupted"},
                                    {"state": "blocked_protected_input_changed"}])
def test_incomplete_receipt_stops_mutation(receipt, tmp_path):
    with pytest.raises(RuntimeError, match="Operación no completada"):
        _require_complete(receipt, tmp_path)


def test_complete_receipt_allows_next_stage(tmp_path):
    _require_complete({"state": "complete"}, tmp_path)


def test_historical_stage_relative_to_workspace(tmp_path, monkeypatch):
    root = tmp_path / "workspace"
    root.mkdir()
    relative = "results/model_1/runs/run_test/run.json"
    source = root / relative
    source.parent.mkdir(parents=True)
    source.write_bytes(b'{"value": 1}')
    rows = [{"path": relative, "sha256": sha256(source.read_bytes()).hexdigest()}]
    stage, _ = prepare_history(root, rows, map_digest="a" * 64, apply=True)
    monkeypatch.chdir(tmp_path)
    _, report = reconcile_history(root, stage.relative_to(root), rows, map_digest="a" * 64)
    assert not report["blockers"]
    assert report["files"][0]["portable_sha256"] == rows[0]["sha256"]


def test_unchanged_stage_rejects_rewritten_payload(tmp_path):
    relative = "results/model_1/runs/run_test/run.json"
    source = tmp_path / relative
    source.parent.mkdir(parents=True)
    source.write_bytes(b'{"value": 1}')
    rows = [{"path": relative, "sha256": sha256(source.read_bytes()).hexdigest()}]
    stage, _ = prepare_history(tmp_path, rows, map_digest="a" * 64, apply=True)
    changed = b'{"value": 2}'
    (stage / "copies" / relative).write_bytes(changed)
    report_path = stage / "portability_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["files"][0]["portable_sha256"] = sha256(changed).hexdigest()
    report_path.write_text(json.dumps(report), encoding="utf-8")
    with pytest.raises(ValueError, match="different checksum"):
        reconcile_history(tmp_path, stage, rows, map_digest="a" * 64)


@pytest.mark.parametrize("raw", [
    '{"a": {}, "a": {}}',
    '{"a": {"destination": "results/a.json", "sha256": 123}}',
    '{"a": {"destination": "results/a.json"}}',
])
def test_invalid_recovery_map_rejected(tmp_path, raw):
    from scripts.maintenance.recovery.package_recovered_history import _mapping

    (tmp_path / "map.json").write_text(raw, encoding="utf-8")
    with pytest.raises(ValueError):
        _mapping(tmp_path, "map.json")


def test_invalid_cli_flags_precede_map_access(monkeypatch):
    import sys
    from scripts.maintenance.recovery import package_recovered_history as command

    def unexpected(*args):
        pytest.fail("Recovery map accessed before argument validation")

    monkeypatch.setattr(command, "_mapping", unexpected)
    monkeypatch.setattr(sys, "argv", ["package_recovered_history", "--stage", "unused"])
    with pytest.raises(SystemExit) as exc:
        command.main()
    assert exc.value.code == 2


@pytest.mark.parametrize("kind,prefix,filename,field", [
    ("log_copy", "log_preview_", "copy_receipt.json", "sealed_groups"),
    ("log_retirement", "log_retirement_", "retirement_receipt.json", "retired_groups"),
])
@pytest.mark.parametrize("destinations", [["unknown"], ["known", "known"], "known"])
def test_log_receipt_rejects_invalid_destinations(tmp_path, kind, prefix, filename, field, destinations):
    from lithiumscope.core.reproducibility import canonical_json_hash
    from lithiumscope.results.organization.verification import _load_receipts

    directory = tmp_path / "results/packaging/migrations" / (prefix + "test")
    directory.mkdir(parents=True)
    baseline = "a" * 64
    plan = {"audit_manifest_sha256": baseline,
            "groups": [{"destination": "known", "files": []}]}
    receipt = {"plan_sha256": canonical_json_hash(plan), "state": "complete",
               field: destinations}
    (directory / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    (directory / filename).write_text(json.dumps(receipt), encoding="utf-8")
    with pytest.raises(ValueError):
        _load_receipts(tmp_path, [(kind, directory)], baseline)


@pytest.mark.parametrize("kind,prefix,filename,field,decision,count_field", [
    ("log_copy", "log_preview_", "copy_receipt.json", "sealed_groups",
     "ready_for_copy_preview", "files_copied"),
    ("log_retirement", "log_retirement_", "retirement_receipt.json", "retired_groups",
     "review_for_retirement", "files_removed"),
])
def test_complete_log_receipt_requires_all_eligible_groups(
        tmp_path, kind, prefix, filename, field, decision, count_field):
    from lithiumscope.core.reproducibility import canonical_json_hash
    from lithiumscope.results.organization.verification import _load_receipts

    directory = tmp_path / "results/packaging/migrations" / (prefix + "test")
    directory.mkdir(parents=True)
    baseline = "a"*64
    plan = {"audit_manifest_sha256": baseline, "groups": [
        {"destination": "known", "decision": decision, "files": []},
        {"destination": "missing", "decision": decision, "files": []}]}
    receipt = {"plan_sha256": canonical_json_hash(plan), "state": "complete",
               field: ["known"], count_field: 0, "protected_inputs_verified": True,
               "index_updated": True}
    (directory / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    (directory / filename).write_text(json.dumps(receipt), encoding="utf-8")
    with pytest.raises(ValueError, match="Incomplete group receipt"):
        _load_receipts(tmp_path, [(kind, directory)], baseline)


def test_complete_cache_receipt_requires_all_planned_files(tmp_path):
    from lithiumscope.core.reproducibility import canonical_json_hash
    from lithiumscope.results.organization.verification import _load_receipts

    directory = tmp_path / "results/packaging/migrations/cache_test"
    directory.mkdir(parents=True)
    baseline = "a"*64
    plan = {"audit_manifest_sha256": baseline, "files": 2, "directories": []}
    receipt = {"plan_sha256": canonical_json_hash(plan), "state": "complete",
               "files_removed": 1, "directories_removed": 0, "files_skipped": 0,
               "directories_skipped": 0, "critical_inputs_verified": True}
    (directory / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    (directory / "receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
    with pytest.raises(ValueError, match="Incomplete cache receipt"):
        _load_receipts(tmp_path, [("cache", directory)], baseline)
