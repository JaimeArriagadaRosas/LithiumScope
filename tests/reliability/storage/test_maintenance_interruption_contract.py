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
