"""Verify local phase-5 evidence and prepare a strictly non-fitting phase-6 plan."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES, POLICY, SOURCE_RUN, EFFECTIVE_CONFIG
from lithiumscope.model_1.fine_tuning.configuration.policy import load_policy, NAME
from lithiumscope.model_1.fine_tuning.reference_inputs.parameter_recovery import inspect_parameters
from lithiumscope.model_1.fine_tuning.reference_inputs.reference import load_competition
from lithiumscope.model_1.fine_tuning.execution.search_space import local_space
from lithiumscope.model_1.fine_tuning.execution.spatial_protocol import outer_train_views


@dataclass(frozen=True)
class VerifiedRefinement:
    prepared: object
    reference: object
    previous_tables: dict
    config: dict
    report: dict
    academic: object = None


def refinement_code_signature():
    """Bind new refinement modules without invalidating legacy phase-5 signatures."""
    from lithiumscope.core.execution.resume import _scientific_code_fingerprint
    package = PROJECT_ROOT / "src/lithiumscope"
    paths = list((package / "model_1/fine_tuning").rglob("*.py"))
    paths += [package / "experiments/model_1/protocols/cohorts.py",
              package / "experiments/model_1/studies/expansion/academic_bridge.py",
              package / "model_1/methodology/reference_benchmarks.py",
              package / "results/excel_exporter.py", package / "results/atomic_exports.py"]
    return canonical_json_hash({"base": _scientific_code_fingerprint("model_1"),
                                "refinement": {p.relative_to(package).as_posix(): file_sha256(p)
                                               for p in sorted(paths)}})


def bind_reference_inputs(reader, evidence):
    """Record every file from the already reviewed EDA, snapshot and archive."""
    from lithiumscope.model_1.validation.reference_checkpoint import RUN, MANIFEST_SHA
    root = reader.root
    eda = root / "results/model_1/eda" / evidence["eda_run_id"]
    eda_manifest = reader.json(eda / "manifest.json", evidence["eda_manifest_sha256"])
    for relative, digest in eda_manifest["artifacts"].items():
        reader.checked(eda / relative, digest)
    archive = root / "results/generalization/model_1_integral_spatial_recovery" / RUN
    manifest = reader.json(archive / "manifest.json", MANIFEST_SHA)
    for relative, digest in manifest["outputs"].items():
        reader.checked(archive / relative, digest)
    snapshot = root / "data/processed/model_1/prepared_versions" / evidence["prepared_identity"]
    metadata = reader.json(snapshot / "manifest.json")
    for relative, digest in metadata["artifacts"].items():
        reader.checked(snapshot / relative, digest)


def refinement_environment():
    import sys
    from importlib.metadata import version
    from lithiumscope.core.reproducibility.fingerprint import _package_versions
    from lithiumscope.resources.manager import cpu_worker_budget
    return {"python": sys.version.split()[0], "packages": {**_package_versions(),
            "openpyxl": version("openpyxl")}, "cpu_worker_budget": cpu_worker_budget()}


def verify_preflight():
    from optuna.trial import FixedTrial
    from lithiumscope.core.configuration.loading import load_config
    from lithiumscope.datasets.management.sources.local import local_training_source
    from lithiumscope.model_1.training.execution.reference_preflight import prepare_reference_phase
    from lithiumscope.model_1.training.factory import get_algorithm
    from lithiumscope.model_1.validation.reference_checkpoint import REFERENCES
    root = PROJECT_ROOT.resolve()
    reader, record, reference, _, _, tables = load_competition(root, SOURCE_RUN)
    recovery = inspect_parameters(root)
    if any(recovery["inputs"].get(k) != v for k, v in reader.hashes.items()):
        raise ValueError("Parameter recovery differs from verified competition")
    for name, digest in recovery["inputs"].items():
        reader.checked(root / name, digest)
    config = load_config("model_1")
    if load_policy(root / "config" / NAME) != EFFECTIVE_CONFIG:
        raise ValueError("Fine-tuning configuration changed since startup; restart before preparation")
    for name in ("app.yaml", "resources.yaml", NAME):
        reader.checked(root / "config" / name)
    # Verify archived bytes, never pretend the relocated live configuration has
    # the historical signature. This phase-6 protocol remains frozen.
    archived_config = root / "results/model_1/runs" / SOURCE_RUN / "config/model_1.yaml"
    reader.checked(archived_config, record["summary"]["config_hashes"]["model_1.yaml"])
    from lithiumscope.core.configuration.loading import read_config
    from lithiumscope.core.configuration.layout import CONFIG_GROUPS
    if config != read_config(archived_config):
        raise ValueError("Historical phase-6 configuration differs from current M1; a new reviewed protocol is required")
    for relative in CONFIG_GROUPS["model_1"]:
        reader.checked(root / "config" / relative)
    source = local_training_source("model_1", config=config)
    source_hash = file_sha256(source)
    reader.checked(source, source_hash)
    prepared, references, evidence = prepare_reference_phase(source, config)
    old = reader.json(root / "results/model_1/runs" / SOURCE_RUN / "manifests/phase5_reference_preflight.json")
    if evidence != old:
        raise ValueError("Live preflight differs from frozen phase-5 evidence")
    bind_reference_inputs(reader, evidence)
    outer_train_views(prepared.x, prepared.y, prepared.groups, reference)
    for name in REFERENCES:
        if not np.allclose(references[name], tables[name].Li_icpms_predicted, rtol=0, atol=1e-8):
            raise ValueError("Live reference predictions differ")
    centers = recovery["centers"]
    for family in FAMILIES:
        for fold in range(1, POLICY.outer_folds + 1):
            center = centers[family][str(fold)]
            space = local_space(family, get_algorithm(family).module.optuna_space, center)
            if space(FixedTrial(center)) != center:
                raise ValueError("Center differs from declared local space")
    from lithiumscope.model_1.fine_tuning.extrapolation.protocol import extrapolation_contract
    from lithiumscope.model_1.fine_tuning.academic.protocol import prepare_academic
    from lithiumscope.model_1.fine_tuning.outcomes.robustness import robustness_contract
    academic = prepare_academic(root, source, prepared)
    for name, digest in academic.report["inputs"].items():
        reader.checked(root / name, digest)
    reader.verify()
    report = {"schema_version": 1, "state": "complete", "source_run": SOURCE_RUN,
              "source_sha256": source_hash, "code_signature": refinement_code_signature(),
              "environment": refinement_environment(),
              "policy": POLICY.contract(), "extrapolation": extrapolation_contract(),
              "effective_configuration": EFFECTIVE_CONFIG,
              "robustness": robustness_contract(),
              "centers": centers, "inputs": reader.hashes, "academic": academic.report,
              "phase5_preflight": evidence, "rows": len(prepared.y),
              "features": len(prepared.x.columns), "groups": int(prepared.groups.nunique()),
              "fits": 0, "promotion": False, "partition_changed": False}
    return VerifiedRefinement(prepared, reference, tables, config, report, academic)
