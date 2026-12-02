"""Consolidate completed development evidence; never fit, save or activate models."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
from lithiumscope.model_1.fine_tuning.outcomes.evidence import OUTPUTS as SPATIAL_OUTPUTS
from lithiumscope.model_1.fine_tuning.academic.evidence import OUTPUTS as ACADEMIC_OUTPUTS
from lithiumscope.model_1.fine_tuning.execution.optimization import exclusive_study
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.excel_exporter import export_workbook
from lithiumscope.model_1.fine_tuning.storage_layout import BASE, area, artifact, require_migrated


def _read_completed(reader, directory, prefix, expected):
    directory = Path(directory)
    base = reader.root / BASE
    if directory.parent != area(base, prefix.rstrip("_")) or not directory.name.startswith(prefix):
        raise ValueError("Unexpected refinement run location")
    folder = directory / "evidence"
    manifest = reader.json(folder / "manifest.json")
    if (manifest["state"] != "complete" or set(manifest["outputs"]) != expected
            or any(manifest[key] is not False for key in
                   ("independent_holdout", "promotion", "full_cohort_fit", "models_saved", "release_eligible"))):
        raise ValueError("Incomplete or incompatible development evidence")
    for name, digest in manifest["outputs"].items():
        reader.checked(folder / name, digest)
    return folder, manifest


def _verify_source_inputs(reader, spatial_preflight, academic_report):
    """Recheck the shared frozen evidence, including relocated logical references."""
    for record in (spatial_preflight, academic_report):
        if (record.get("state") != "complete" or record.get("fits") != 0
                or record.get("promotion") is not False
                or not isinstance(record.get("inputs"), dict) or not record["inputs"]):
            raise ValueError("Incomplete source preflight evidence")
    if spatial_preflight.get("partition_changed") is not False:
        raise ValueError("Refinement partition changed")
    inputs = spatial_preflight["inputs"]
    if any(inputs.get(name) != digest for name, digest in academic_report["inputs"].items()):
        raise ValueError("Academic source inputs differ from shared preflight")
    if spatial_preflight["source_sha256"] not in inputs.values():
        raise ValueError("Frozen source digest is not bound to preflight")
    for name, digest in inputs.items():
        if (not isinstance(digest, str) or len(digest) != 64
                or any(c not in "0123456789abcdef" for c in digest)):
            raise ValueError("Invalid source input digest")
        reader.checked(reader.root / name, digest)
    reader.verify()


def _summary(reader, spatial_run, academic_run):
    spatial, sm = _read_completed(reader, spatial_run, "spatial_", SPATIAL_OUTPUTS)
    academic, am = _read_completed(reader, academic_run, "academic_", ACADEMIC_OUTPUTS)
    sp, ac = sm["contract"]["preflight"], am["contract"]
    if (sp["source_sha256"] != ac["source_sha256"] or sp["code_signature"] != ac["code_signature"]
            or sp["environment"] != ac["environment"]
            or sp["academic"] != ac["academic"] or sm["contract"]["device"] != ac["device"]
            or am["direct_comparability"] is not False or am["release_eligible"] is not False):
        raise ValueError("Academic and spatial runs do not share the verified preparation")
    _verify_source_inputs(reader, sp, ac["academic"])
    decision = reader.json(spatial / "development_decision.json", sm["outputs"]["development_decision.json"])
    if (any(decision[key] is not False for key in
            ("academic_used_for_selection", "promotion", "release_eligible", "full_cohort_fit", "independent_holdout"))
            or decision["nominee"] != sm["nominee"]):
        raise ValueError("Invalid development decision")
    spatial_table = reader.csv(spatial / "development_decision.csv")
    ranking = reader.csv(spatial / "ranking.csv")
    academic_table = reader.csv(academic / "summary.csv")
    eligible = spatial_table.loc[spatial_table.development_nomination_eligible.eq(True), "variant_id"].tolist()
    if (eligible != sm["eligible_development_candidates"]
            or decision["nominee"] != (eligible[0] if eligible else None)
            or academic_table.release_eligible.any() or academic_table.direct_comparability.any()):
        raise ValueError("Consolidated decision differs from source evidence")
    academic_candidates = academic_table.loc[academic_table.role.eq("candidate")]
    academic_targets = academic_candidates.loc[academic_candidates.both_better.eq(True), "variant_id"].tolist()
    report = {"schema_version": 1, "state": "complete",
              "scope": "retrospective_development_summary", "spatial_nominee": decision["nominee"],
              "academic_numeric_target_candidates": academic_targets,
              "academic_used_for_spatial_selection": False, "direct_comparability": False,
              "independent_holdout": False, "release_eligible": False, "promotion": False,
              "full_cohort_fit": False, "fits": 0,
              "spatial_run": Path(spatial_run).name, "academic_run": Path(academic_run).name}
    return report, {"spatial_decision": spatial_table, "spatial_ranking": ranking,
                    "academic_summary": academic_table,
                    "scope": pd.DataFrame([report])}


def consolidate_development(root, spatial_run, academic_run):
    from lithiumscope.model_1.fine_tuning.storage_layout import _safe_directory

    reader = Reader(root)
    report, sheets = _summary(reader, spatial_run, academic_run)
    reader.verify()
    report["inputs"] = dict(reader.hashes)
    identity = canonical_json_hash(report)
    require_migrated(reader.root / BASE)
    folder = _safe_directory(artifact(reader.root / BASE, "summary", f"summary_{identity[:20]}"),
                             reader.root)
    with exclusive_study(folder / "consolidation"):
        manifest_path = folder / "manifest.json"
        if manifest_path.exists():
            manifest = reader.json(manifest_path)
            if manifest["report"] != report or set(manifest["outputs"]) != {"summary.json", "development_report.xlsx"}:
                raise ValueError("Consolidated manifest differs")
            for name, digest in manifest["outputs"].items():
                reader.checked(folder / name, digest)
            reader.verify()
            return folder
        paths = [write_json(folder / "summary.json", report),
                 export_workbook(folder / "development_report.xlsx", sheets, include_index=True)]
        reader.verify()
        write_json(manifest_path, {"report": report, "outputs": {p.name: file_sha256(p) for p in paths}})
    return folder
