"""Regression coverage for reference semantics; no historical evidence mutation."""
import json

import pytest

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.review.audit import run_audit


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
    from lithiumscope.results.packaging.review.audit import _preflight_protection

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
    from lithiumscope.results.packaging.review.audit import _preflight_protection

    previous = "results/model_1/final_data_preparation/run/manifest.json"
    current = "results/model_1/data_preparation/preparation/run/manifest.json"
    report = put(tmp_path, "results/model_1/fine_tuning/preflight_test/preflight.json",
                 {"state": "complete", "fits": 0, "inputs": {previous: "a" * 64, current: "b" * 64}})
    rows = [{"path": report.relative_to(tmp_path).as_posix(), "hash_state": "verified",
             "sha256": file_sha256(report), "mtime_ns": str(report.stat().st_mtime_ns)}]
    with pytest.raises(ValueError, match="Conflicting digests"):
        _preflight_protection(tmp_path, rows, verify_live=False)


def test_split_historical_paths_resolve_only_registered_artifacts(tmp_path):
    from lithiumscope.results.organization.relocations import (
        SPLIT_ARTIFACT_RELOCATIONS, canonical_reference,
    )
    from lithiumscope.results.packaging.review.provenance import discover

    assert len(SPLIT_ARTIFACT_RELOCATIONS) == 51
    assert len(set(SPLIT_ARTIFACT_RELOCATIONS.values())) == 51
    payloads = {}
    rows = []
    for previous, current in SPLIT_ARTIFACT_RELOCATIONS.items():
        assert canonical_reference(previous) == current
        payload = put(tmp_path, current, "historical payload")
        digest = file_sha256(payload)
        payloads[previous] = digest
        rows.append({"path": current, "sha256": digest, "hash_state": "verified",
                     "size_bytes": payload.stat().st_size})
    unknown = "results/predictions/unregistered_run/model_1/predictions.csv"
    assert canonical_reference(unknown) == unknown
    owner = "docs/scientific/continuity/state.json"
    source = put(tmp_path, owner, {"inputs": {**payloads, unknown: "0" * 64}})
    before = file_sha256(source)
    rows.append({"path": owner, "sha256": before, "hash_state": "verified",
                 "size_bytes": source.stat().st_size})
    # Some payloads are themselves manifest-like JSON; scope to the owner's references.
    edges, missing, _, _ = discover(tmp_path, rows)
    assert {e["target"] for e in edges if e["owner"] == owner and e["status"] == "verified"} == (
        set(SPLIT_ARTIFACT_RELOCATIONS.values()))
    assert [e["target"] for e in missing if e["owner"] == owner] == [unknown]
    assert file_sha256(source) == before

    rows[0]["sha256"] = "1" * 64
    _, missing, _, _ = discover(tmp_path, rows)
    assert any(e["target"] == rows[0]["path"] and e["status"] == "hash_mismatch" for e in missing)


def test_historical_disabled_m2_routes_classify_without_claiming_availability(tmp_path):
    from lithiumscope.results.packaging.review.dependency_review import review_dependencies

    old_cohort = "results/scientific_simulations/m2_rededge_v4_20261113/cohort_783"
    old_expansion = ("results/scientific_simulations/vnext_20261106/"
                     "georoc_source_validation/georoc_B_screened_sites.csv")
    from lithiumscope.core.configuration.layout import CONFIG_GROUPS, CONFIG_SECTIONS
    import yaml
    parts = {relative: {"schema_version": 1, **{key: {} for key in CONFIG_SECTIONS[relative]}}
             for relative in CONFIG_GROUPS["model_2"]}
    parts["models/model_2/data.yaml"]["training"] = {
        "frozen_expected_rows": 706,
        "expansion": {"enabled": False, "source_audit_path":
            "results/experiments/integrated/vnext_20261106/georoc_source_validation/georoc_B_screened_sites.csv"},
        "spectral_v4": {"expanded_783": "results/model_2/experiments/representation/rededge_v4/cohort_783"},
    }
    rows = []
    for relative, payload in parts.items():
        name = f"config/{relative}"
        config = put(tmp_path, name, yaml.safe_dump(payload))
        rows.append({"path": name, "hash_state": "verified", "sha256": file_sha256(config)})
    missing = [{"owner": "results/model_2/eda/old/manifest.json", "target": target,
                "kind": "configuration_reference", "status": "missing", "expected_sha256": ""}
               for target in (old_cohort, old_expansion, "data/required.csv")]
    report = review_dependencies(tmp_path, rows, missing)
    assert report["counts"] == {"alternate_783_cohort_unavailable": 1,
                                "current_expansion_disabled": 1, "unresolved_requires_review": 1}
    assert report["resolved_by_classification"] == 0
    assert all(not row["historical_availability_verified"] and not row["deletion_authorized"]
               for row in report["references"])
