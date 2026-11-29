"""Review historical M2 paths against the current configuration without changing evidence."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from lithiumscope.results.packaging.inventory import reparse
from lithiumscope.core.hashing import file_sha256
from lithiumscope.results.organization.relocations import canonical_reference


def _config(root, rows):
    path = root / "config/model_2.yaml"
    row = next((r for r in rows if r["path"] == "config/model_2.yaml"), None)
    if not row or row["hash_state"] != "verified":
        return {}, None
    try:
        import yaml
        if reparse(path) or file_sha256(path) != row["sha256"]:
            return {}, None
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
        if file_sha256(path) != row["sha256"] or not isinstance(config, dict):
            return {}, None
        return config, row["sha256"]
    except (OSError, ValueError, yaml.YAMLError):
        return {}, None


def review_dependencies(root, rows, missing):
    config, digest = _config(Path(root), rows)
    training = config.get("training", {})
    if not isinstance(training, dict):
        training = {}
    expansion = training.get("expansion", {})
    prospective = config.get("prospective_evaluation", {})
    spectral = training.get("spectral_v4", {})
    routes = {}

    def add(section, fields, classification):
        if not isinstance(section, dict):
            return
        for key in fields:
            value = section.get(key)
            if isinstance(value, str):
                routes[value.replace("\\", "/")] = classification

    if isinstance(expansion, dict) and expansion.get("enabled") is False:
        add(expansion, ("source_audit_path", "state_dir", "patch_dir", "output_manifest_path",
                        "feature_cache_path"), "current_expansion_disabled")
    if isinstance(prospective, dict) and prospective.get("enabled") is False:
        add(prospective, ("plan_path",), "current_prospective_disabled")
    add(training, ("partial_manifest_path", "failures_path"), "acquisition_checkpoint_or_failure_output")
    if isinstance(expansion, dict) and expansion.get("enabled") is False and training.get("frozen_expected_rows") == 706:
        add(spectral, ("expanded_783",), "alternate_783_cohort_unavailable")
    reviewed = []
    for edge in missing:
        classification = "unresolved_requires_review"
        if (edge["kind"] == "configuration_reference" and edge["status"] == "missing"
                and edge["owner"].startswith("results/model_2/eda/")):
            classification = routes.get(canonical_reference(edge["target"]), classification)
        reviewed.append({**edge, "classification": classification,
                         "historical_availability_verified": False,
                         "deletion_authorized": False})
    return {"schema_version": 1, "current_config_sha256": digest,
            "counts": dict(Counter(r["classification"] for r in reviewed)),
            "distinct_targets": len({r["target"] for r in reviewed}),
            "references": reviewed, "resolved_by_classification": 0,
            "note": "Current configuration does not establish historical availability or authorize deletion."}
