"""Integrated opt-in M1 preparation audit; never materialize training checkpoints."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from lithiumscope.datasets.management.candidate_paths import candidate_root
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.datasets.management.snapshots import verify_snapshot
from lithiumscope.model_1.diagnostics.data_lifecycle import (
    CANDIDATE, PREPARED, prepared_reference, same_frame, changed_columns, _exclusions, _parity,
)
from lithiumscope.model_1.diagnostics.lithology_review import compare_categories
from lithiumscope.model_1.preparation.policy import CANDIDATE_POLICY, resolve_preparation_policy
from lithiumscope.model_1.preparation.training_data import prepare_training_data
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema

FROZEN_SHA = "94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94"
DATA_SHA = "7bee44de5c8e247d248e17eab1cfd2e2caab4bff63e2a7b8dc50c1c50a31cfd5"


def audit(candidate_folder, prepared_folder, output_root):
    snapshot = verify_snapshot(candidate_folder)
    if snapshot["identity"]["sources"]["frozen"] != FROZEN_SHA or snapshot["data_sha256"] != DATA_SHA:
        raise ValueError("Reviewed metadata candidate required")
    ref_x, ref_y, ref_groups = prepared_reference(prepared_folder, FROZEN_SHA)
    path = candidate_folder / "dataset.csv"
    baseline = prepare_training_data(path, csv_policy="whole_file_v1")
    proposed = prepare_training_data(path, preparation_policy=CANDIDATE_POLICY)
    reference = compare_categories(baseline.raw_frame).loc[baseline.x.index]
    expected = baseline.x.copy()
    expected["Rock_type"] = reference.candidate_category
    schema_payload = asdict(proposed.schema)
    roundtrip = FeatureSchema(**json.loads(json.dumps(schema_payload)))
    checks = {
        "historical_rows_and_columns": proposed.x.index.equals(ref_x.index) and list(proposed.x) == list(ref_x),
        "historical_target": same_frame(proposed.y.to_frame("target"), ref_y.to_frame("target")),
        "historical_groups": same_frame(proposed.groups.to_frame("group"), ref_groups.to_frame("group")),
        "same_exclusions": same_frame(_exclusions(baseline), _exclusions(proposed)),
        "same_censoring": baseline.audit.censoring == proposed.audit.censoring,
        "same_schema_except_policy": replace(proposed.schema, preparation_policy=None) == baseline.schema,
        "policy_carried_in_schema": proposed.schema.preparation_policy == CANDIDATE_POLICY,
        "schema_roundtrip": roundtrip == proposed.schema,
        "whole_file_reader_selected": proposed.raw_frame.attrs.get("tabular_source", {}).get("csv_policy") == "whole_file_v1",
        "only_rock_type_changed": changed_columns(baseline.x, proposed.x) == ["Rock_type"],
        "matches_reviewed_mapping": same_frame(expected, proposed.x),
        "inference_parity": _parity(proposed),
        "historical_inference_parity": _parity(baseline),
    }
    if verify_snapshot(candidate_folder) != snapshot or file_sha256(path) != DATA_SHA:
        raise ValueError("Candidate changed during audit")
    report = {
        "scope": "integrated_deterministic_preparation_no_fits",
        "state": "passed" if all(checks.values()) else "review_required",
        "policy": asdict(resolve_preparation_policy(CANDIDATE_POLICY, 2)),
        "candidate_version": snapshot["version_id"], "historical_prepared_id": prepared_folder.name,
        "checks": checks, "schema": schema_payload, "prepared_rows": len(proposed.x),
        "predictors": len(proposed.x.columns),
        "changed_rock_rows": int(baseline.x.Rock_type.ne(proposed.x.Rock_type).sum()),
        "fits": 0, "production_changed": False, "training_admission_authorized": False,
        "pending": ["source-aware QC and censoring", "physical identity and grouping",
                    "all schema serializers and consumers", "cache and model signatures",
                    "new training authorization"],
    }
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        folder = Path(temp) / destination.name
        folder.mkdir()
        reference.assign(bound_category=proposed.x.Rock_type).rename_axis("frozen_row").to_csv(folder / "mapping.csv")
        (folder / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        artifacts = {p.name: file_sha256(p) for p in sorted(folder.iterdir())}
        (folder / "manifest.json").write_text(json.dumps({"artifacts": artifacts}, indent=2), encoding="utf-8")
        folder.rename(destination)
    return destination, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "metadata" / CANDIDATE)
    parser.add_argument("--prepared", type=Path, default=PROJECT_ROOT / "data/processed/model_1/prepared_versions" / PREPARED)
    args = parser.parse_args()
    folder, report = audit(args.candidate, args.prepared, RESULTS_DIR / "model_1/diagnostics/preparation_policy_review")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "passed" else 10


if __name__ == "__main__":
    raise SystemExit(main())
