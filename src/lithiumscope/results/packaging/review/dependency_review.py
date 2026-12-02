"""Review historical M2 paths against the current configuration without changing evidence."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from lithiumscope.results.packaging.review.inventory import reparse
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.organization.relocations import canonical_reference


def _config(root, rows):
    from lithiumscope.core.configuration.layout import CONFIG_GROUPS
    from lithiumscope.core.configuration.loading import read_group
    from lithiumscope.core.reproducibility import canonical_json_hash
    import yaml

    inventory = {row["path"]: row for row in rows}
    digests = {}
    try:
        for relative in CONFIG_GROUPS["model_2"]:
            name = f"config/{relative}"
            path = root / name
            row = inventory.get(name)
            if not row or row["hash_state"] != "verified" or reparse(path):
                return {}, None
            digest = file_sha256(path)
            if digest != row["sha256"]:
                return {}, None
            digests[name] = digest
        config = read_group("model_2", root / "config")
        if any(file_sha256(root / name) != digest for name, digest in digests.items()):
            return {}, None
        return config, canonical_json_hash(digests)
    except (OSError, ValueError, TypeError, yaml.YAMLError):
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
