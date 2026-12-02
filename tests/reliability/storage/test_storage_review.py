import json
from lithiumscope.results.packaging.review.audit import run_audit


def put(root, name, content):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_current_disabled_configuration_does_not_resolve_missing_history(tmp_path):
    from lithiumscope.core.configuration.layout import CONFIG_GROUPS, CONFIG_SECTIONS
    import yaml
    for relative in CONFIG_GROUPS["model_2"]:
        payload = {"schema_version": 1, **{key: {} for key in CONFIG_SECTIONS[relative]}}
        if "training" in payload:
            payload["training"] = {"frozen_expected_rows": 706, "expansion": {
                "enabled": False, "patch_dir": "data/raw/model_2/alternate/patches"},
                "spectral_v4": {"expanded_783": "results/alternate/783"}}
        put(tmp_path, "config/" + relative, yaml.safe_dump(payload))
    put(tmp_path, "results/model_2/eda/old/manifest.json", json.dumps({
        "effective_config": {"training": {"patch_dir": "data/raw/model_2/alternate/patches",
                                          "other": "results/alternate/783"}},
        "source_path": "data/raw/model_2/required.csv"}))
    directory, report = run_audit(tmp_path)
    review = json.loads((directory / "dependency_review.json").read_text())
    assert review["counts"] == {"current_expansion_disabled": 1,
                                "alternate_783_cohort_unavailable": 1,
                                "unresolved_requires_review": 1}
    assert report["unresolved_dependencies"] == 3
    assert review["resolved_by_classification"] == 0
    assert not any(r["deletion_authorized"] for r in review["references"])


def test_duplicates_keep_distinct_scientific_identity(tmp_path):
    put(tmp_path, "results/model_1/runs/one/predictions.csv", "a,b\n1,2\n")
    put(tmp_path, "results/model_1/runs/two/predictions.csv", "a,b\n1,2\n")
    put(tmp_path, "data/processed/model_1/source.csv", "a,b\n1,2\n")
    directory, report = run_audit(tmp_path)
    review = json.loads((directory / "duplicate_review.json").read_text())
    assert review["groups"] == 1
    assert review["categories"] == {"preserve_data_model_identity": 1}
    assert review["authorized_delete_bytes"] == 0
    assert not review["deletion_authorized"]
    assert len(review["groups_review"][0]["members"]) == 3
    assert report["duplicate_groups"] == 1
