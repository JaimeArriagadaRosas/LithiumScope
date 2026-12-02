"""Compare historical chunked and opt-in whole-file CSV preparation without fits."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
import warnings

import pandas as pd

from lithiumscope.datasets.management.candidate_paths import candidate_root
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.datasets.management.snapshots import verify_snapshot
from lithiumscope.datasets.management.sources.local import local_training_source
from lithiumscope.model_1.diagnostics.data_lifecycle import (
    CANDIDATE, PREPARED, prepared_reference, same_frame, _exclusions, _parity,
)
from lithiumscope.model_1.preparation.training_data import prepare_training_data

POLICY = "whole_file_v1"
FROZEN_SHA = "94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94"


def raw_profile(old, new):
    if not old.index.equals(new.index) or list(old.columns) != list(new.columns):
        raise ValueError("CSV rows or columns changed")
    records = []
    for name in old:
        a, b = old[name], new[name]
        present = a.notna() & b.notna()
        type_changes = sum(type(x) is not type(y) for x, y in zip(a[present], b[present], strict=True))
        text_changes = int(a[present].astype(str).ne(b[present].astype(str)).sum())
        records.append({"column": name, "legacy_dtype": str(a.dtype), "whole_file_dtype": str(b.dtype),
                        "nonmissing_cell_type_changes": int(type_changes),
                        "nonmissing_text_representation_changes": text_changes,
                        "missingness_changes": int(a.isna().ne(b.isna()).sum())})
    return records


def prepare_with_warnings(path, policy):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", pd.errors.DtypeWarning)
        prepared = prepare_training_data(path, csv_policy=policy)
    # Keep warnings observable in console and report, rather than silently suppressing them.
    messages = []
    for item in caught:
        if issubclass(item.category, pd.errors.DtypeWarning):
            messages.append(str(item.message))
        print(f"    [{item.category.__name__}] {item.message}")
    return prepared, messages


def compare_inputs(path, reference=None):
    digest = file_sha256(path)
    old, old_warnings = prepare_with_warnings(path, "legacy_chunked")
    new, new_warnings = prepare_with_warnings(path, POLICY)
    profile = raw_profile(old.raw_frame, new.raw_frame)
    checks = {
        "same_prepared_matrix": same_frame(old.x, new.x),
        "same_target": same_frame(old.y.to_frame("target"), new.y.to_frame("target")),
        "same_groups": same_frame(old.groups.to_frame("group"), new.groups.to_frame("group")),
        "same_schema": old.schema == new.schema,
        "same_exclusions": same_frame(_exclusions(old), _exclusions(new)),
        "same_censoring_evidence": old.audit.censoring == new.audit.censoring,
        "same_raw_missingness": all(not row["missingness_changes"] for row in profile),
        "whole_file_inference_parity": _parity(new),
        "whole_file_no_dtype_warning": not new_warnings,
    }
    if reference is not None:
        x, y, groups = reference
        checks.update(historical_matrix_reproduced=same_frame(new.x, x),
                      historical_target_reproduced=same_frame(new.y.to_frame("target"), y.to_frame("target")),
                      historical_groups_reproduced=same_frame(new.groups.to_frame("group"), groups.to_frame("group")))
    if file_sha256(path) != digest:
        raise ValueError("Input changed during CSV policy audit")
    return {"source_sha256": digest, "rows": len(new.raw_frame), "prepared_rows": len(new.x),
            "predictors": len(new.x.columns), "legacy_dtype_warnings": old_warnings,
            "whole_file_dtype_warnings": new_warnings, "checks": checks,
            "nonmissing_cell_type_changes": sum(row["nonmissing_cell_type_changes"] for row in profile)}, profile


def audit(candidate_folder, prepared_folder, output_root):
    frozen_path = local_training_source("model_1")
    if file_sha256(frozen_path) != FROZEN_SHA:
        raise ValueError("Historical source hash mismatch")
    snapshot = verify_snapshot(candidate_folder)
    if snapshot["identity"]["sources"]["frozen"] != FROZEN_SHA:
        raise ValueError("Candidate source mismatch")
    reference = prepared_reference(prepared_folder, FROZEN_SHA)
    results, profiles = {}, {}
    for label, path, ref in (("frozen", frozen_path, reference),
                             ("candidate", candidate_folder / "dataset.csv", None)):
        results[label], profiles[label] = compare_inputs(path, ref)
    if verify_snapshot(candidate_folder) != snapshot or file_sha256(frozen_path) != FROZEN_SHA:
        raise ValueError("Inputs changed during audit")
    report = {"scope": "csv_policy_preparation_comparison_no_fits",
              "state": "passed" if all(all(r["checks"].values()) for r in results.values()) else "review_required",
              "csv_policy": POLICY, "pandas_version": pd.__version__,
              "candidate_version": snapshot["version_id"], "historical_prepared_id": prepared_folder.name,
              "inputs": results, "fits": 0, "production_changed": False,
              "limitations": ["Whole-file inference uses more memory than chunked inference",
                              "Does not certify raw lexical identifiers or source-specific NA semantics",
                              "No warning filter or active policy change",
                              "No estimator fitted; full contract binding and consumers remain pending"]}
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        folder = Path(temp) / destination.name
        folder.mkdir()
        for label, profile in profiles.items():
            pd.DataFrame(profile).to_csv(folder / f"{label}_raw_profile.csv", index=False)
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
    folder, report = audit(args.candidate, args.prepared, RESULTS_DIR / "model_1/diagnostics/csv_policy_review")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "passed" else 10


if __name__ == "__main__":
    raise SystemExit(main())
