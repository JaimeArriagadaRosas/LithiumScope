"""Regression coverage for reference semantics; no historical evidence mutation."""
import json

import pytest

from lithiumscope.core.hashing import file_sha256
from lithiumscope.results.packaging.audit import run_audit


def put(root, name, data):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data) if isinstance(data, (dict, list)) else data, encoding="utf-8")
    return path


def dependencies(root):
    directory, report = run_audit(root)
    graph = json.loads((directory / "dependencies.json").read_text())
    return graph["edges"], graph["issues"], report


def test_candidate_digest_is_not_a_filename(tmp_path):
    file = put(tmp_path, "results/model_1/experiments/data_sources/profiles/one/tables/candidate_view.csv", "x,y\n1,2\n")
    digest = file_sha256(file)
    owner = "results/model_1/candidate_audit/run/manifest.json"
    put(tmp_path, owner, {"artifacts": {"candidate_sha256": digest, "manifest_sha256": "0" * 64,
                                      "actually_missing.csv": "1" * 64}})
    edges, _, report = dependencies(tmp_path)
    assert any(e["target"] == file.relative_to(tmp_path).as_posix() and e["status"] == "verified" for e in edges)
    assert not any(e["target"].endswith("/candidate_sha256") for e in edges)
    assert report["unresolved_by_kind"] == {"metadata_hash_reference": 1, "artifact_hash": 1}


def test_glob_expands_only_verified_direct_children(tmp_path):
    put(tmp_path, "data/raw/model_1/georoc/a.csv", "x")
    put(tmp_path, "data/raw/model_1/georoc/sub/b.csv", "y")
    put(tmp_path, "results/model_1/eda/run/manifest.json",
        {"effective_config": {"source": "data/raw/model_1/georoc/*.csv",
                              "other": "data/raw/model_1/other/*.csv"}})
    edges, _, report = dependencies(tmp_path)
    assert [e["target"] for e in edges if e["kind"] == "pattern_match"] == ["data/raw/model_1/georoc/a.csv"]
    assert report["unresolved_by_kind"] == {"unresolved_pattern": 1}


def test_historical_diagnostics_not_paths_and_config_absence_remains_visible(tmp_path):
    owner = "results/tests/run/summary.json"
    put(tmp_path, owner, {"details": {"errors": [
        "src/lithiumscope/a.py:17: lithiumscope.datasets.validation.paths -> lithiumscope.datasets.management.paths",
        "data/required.csv"]}})
    put(tmp_path, "results/model_2/eda/run/manifest.json",
        {"effective_config": {"training": {"partial_manifest": "data/model_2/optional.csv"}},
         "source_path": "data/model_2/required.csv"})
    edges, _, report = dependencies(tmp_path)
    assert not any(" -> " in e["target"] for e in edges)
    assert report["unresolved_by_kind"] == {"path_reference": 2, "configuration_reference": 1}


def test_scientific_fold_list_supported_without_rewriting(tmp_path):
    path = put(tmp_path, "results/model_2/runs/run/manifests/scientific_folds.json", [{"fold": 1}])
    before = file_sha256(path)
    _, issues, _ = dependencies(tmp_path)
    assert not any(e["path"] == path.relative_to(tmp_path).as_posix() for e in issues)
    assert file_sha256(path) == before


def test_relocated_m1_reference_resolves_without_rewriting_manifest(tmp_path):
    file = put(tmp_path, "results/model_1/data_preparation/preparation/run/manifest.json", {"state": "complete"})
    previous = "results/model_1/final_data_preparation/run/manifest.json"
    source = put(tmp_path, "results/model_1/fine_tuning/run/manifest.json",
                 {"inputs": {previous: file_sha256(file)}})
    before = file_sha256(source)
    edges, _, _ = dependencies(tmp_path)
    assert any(e["target"] == file.relative_to(tmp_path).as_posix() and e["status"] == "verified" for e in edges)
    assert file_sha256(source) == before


def test_maintenance_protects_relocated_frozen_preflight(tmp_path):
    from lithiumscope.results.packaging.cache_cleanup import _preflight_protection

    previous = "results/generalization/model_1_integral_spatial_recovery/run/predictions.csv"
    current = "results/model_1/experiments/integration/spatial_recovery/run/predictions.csv"
    payload = put(tmp_path, current, "truth,prediction\n1,2\n")
    digest = file_sha256(payload)
    report = put(tmp_path, "results/model_1/fine_tuning/preflight_test/preflight.json",
                 {"state": "complete", "fits": 0, "inputs": {previous: digest}})
    original = file_sha256(report)
    rows = [{"path": report.relative_to(tmp_path).as_posix(), "hash_state": "verified",
             "sha256": original, "mtime_ns": str(report.stat().st_mtime_ns)}]
    protected, latest = _preflight_protection(tmp_path, rows)
    assert {previous, current} <= protected
    assert latest[current] == digest
    assert previous not in latest
    assert file_sha256(report) == original
    payload.write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="Changed or unsafe file"):
        _preflight_protection(tmp_path, rows)


def test_maintenance_rejects_conflicting_relocated_digests(tmp_path):
    from lithiumscope.results.packaging.cache_cleanup import _preflight_protection

    previous = "results/model_1/final_data_preparation/run/manifest.json"
    current = "results/model_1/data_preparation/preparation/run/manifest.json"
    report = put(tmp_path, "results/model_1/fine_tuning/preflight_test/preflight.json",
                 {"state": "complete", "fits": 0, "inputs": {previous: "a" * 64, current: "b" * 64}})
    rows = [{"path": report.relative_to(tmp_path).as_posix(), "hash_state": "verified",
             "sha256": file_sha256(report), "mtime_ns": str(report.stat().st_mtime_ns)}]
    with pytest.raises(ValueError, match="Conflicting digests"):
        _preflight_protection(tmp_path, rows, verify_live=False)
