import pytest

import json

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.history.historical_portability import prepare_history
from lithiumscope.results.packaging.history.history_reconciliation import reconcile_history


def put(root, relative, content):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content), encoding="utf-8")
    return {"path": relative, "sha256": file_sha256(path)}


def test_explicit_hash_chain_reconciled_without_modifying_originals(tmp_path):
    prefix = "results/model_1/runs/old/"
    child = put(tmp_path, prefix + "child.json", {"hostname": "old-machine", "rmse": 1.2})
    owner = put(tmp_path, prefix + "run.json", {"outputs": {"child.json": child["sha256"]}})
    top = put(tmp_path, prefix + "manifest.json", {"outputs": {"run.json": owner["sha256"]}})
    rows = [child, owner, top]
    stage, _ = prepare_history(tmp_path, rows, map_digest="a"*64, apply=True)
    output, report = reconcile_history(tmp_path, stage, rows, map_digest="a"*64, apply=True)
    assert report["internal_hash_contracts_reconciled"]
    assert len(report["hash_changes"]) == 2
    assert len(report["groups"]) == 1
    assert not report["package_authorized"]
    for row in rows:
        assert file_sha256(tmp_path / row["path"]) == row["sha256"]
    copy = output / "workspace" / prefix
    assert json.loads((copy/"run.json").read_text())["outputs"]["child.json"] == file_sha256(copy/"child.json")
    assert json.loads((copy/"manifest.json").read_text())["outputs"]["run.json"] == file_sha256(copy/"run.json")


def test_missing_external_and_unbound_changed_hash_block(tmp_path):
    prefix = "results/model_2/runs/old/"
    child = put(tmp_path, prefix + "child.json", {"username": "old-user"})
    owner = put(tmp_path, prefix + "run.json", {
        "source_path": "data/raw/absent.csv", "source_sha256": "b"*64,
        "unknown_sha256": child["sha256"]})
    rows = [child, owner]
    stage, _ = prepare_history(tmp_path, rows, map_digest="a"*64, apply=True)
    _, report = reconcile_history(tmp_path, stage, rows, map_digest="a"*64)
    assert not report["internal_hash_contracts_reconciled"]
    assert "external_missing_or_hash_conflict" in report["blocker_counts"]
    assert "unbound_hash_matches_modified_historical_artifact" in report["blocker_counts"]
    assert not report["package_authorized"]


def test_historical_derivative_reproduces_path_and_identity_changes(tmp_path):
    source = put(tmp_path, "results/model_1/runs/old/run.json", {
        "source_path": "D:/old/LithiumScope/data/raw/samples.csv", "username": "old-user",
        "rmse": 1.25, "r2": 0.51})
    external = tmp_path / "data/raw/samples.csv"
    external.parent.mkdir(parents=True)
    external.write_text("x\n1\n")
    stage, _ = prepare_history(tmp_path, [source], map_digest="a"*64,
                               old_roots=["D:/old/LithiumScope"], apply=True)
    _, report = reconcile_history(tmp_path, stage, [source], map_digest="a"*64)
    assert not report["blockers"]


@pytest.mark.parametrize("suffix,original,modified", [
    (".json", '{"hostname": "old-machine", "rmse": 1.25}',
     '{"hostname": null, "rmse": 0.1}'),
    (".csv", 'source_path,actual,predicted\nD:/old/LithiumScope/data/raw/samples.csv,10,9.12345\n',
     'source_path,actual,predicted\ndata/raw/samples.csv,10,0.1\n'),
])
def test_staged_scientific_values_cannot_change_even_with_rewritten_report(tmp_path, suffix, original, modified):
    relative = "results/model_1/runs/old/table" + suffix
    path = tmp_path / relative
    path.parent.mkdir(parents=True)
    path.write_text(original, encoding="utf-8")
    rows = [{"path": relative, "sha256": file_sha256(path)}]
    stage, _ = prepare_history(tmp_path, rows, map_digest="a"*64,
                               old_roots=["D:/old/LithiumScope"], apply=True)
    target = stage / "copies" / relative
    target.write_text(modified, encoding="utf-8")
    report_path = stage / "portability_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["files"][0]["portable_sha256"] = file_sha256(target)
    report_path.write_text(json.dumps(report), encoding="utf-8")
    with pytest.raises(ValueError, match="permitted transformations"):
        reconcile_history(tmp_path, stage, rows, map_digest="a"*64)
