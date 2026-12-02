"""Compare the opt-in reported lithology policy with historical preparation."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import pandas as pd

from lithiumscope.datasets.management.candidate_paths import candidate_root
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.datasets.management.snapshots import verify_snapshot
from lithiumscope.datasets.validation.tabular.missing_values import normalize_missing_values
from lithiumscope.model_1.diagnostics.data_lifecycle import (
    CANDIDATE, PREPARED, prepared_reference, changed_columns, same_frame,
)
from lithiumscope.model_1.preparation.category_cleaning import clean_categories
from lithiumscope.model_1.preparation.rock_taxonomy import ROCK_POLICY, classify_reported_rock
from lithiumscope.model_1.preparation.training_data import prepare_training_data

FROZEN_SHA = "94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94"


def compare_categories(raw):
    cleaned = normalize_missing_values(raw)
    historical = clean_categories(cleaned, "common", version=2)
    candidate = clean_categories(cleaned, "common", version=2, rock_policy=ROCK_POLICY)
    table = pd.DataFrame({
        "source_dataset": raw.source_dataset,
        "reported_rock": raw.Rock_type.astype("string").fillna("(missing)"),
        "historical_category": historical.Rock_type,
        "candidate_category": candidate.Rock_type,
        "review_state": raw.Rock_type.map(lambda value: classify_reported_rock(value)[1]),
    }, index=raw.index)
    if changed_columns(historical, candidate) not in ([], ["Rock_type"]):
        raise ValueError("Unexpected change outside Rock_type")
    return table


def audit(candidate_folder, prepared_folder, output_root):
    snapshot = verify_snapshot(candidate_folder)
    if snapshot["identity"]["sources"]["frozen"] != FROZEN_SHA:
        raise ValueError("Metadata candidate source mismatch")
    ref_x, ref_y, ref_groups = prepared_reference(prepared_folder, FROZEN_SHA)
    path = candidate_folder / "dataset.csv"
    prepared = prepare_training_data(path)
    table = compare_categories(prepared.raw_frame)
    retained = table.loc[prepared.x.index].copy()
    hypothetical = prepared.x.copy()
    hypothetical["Rock_type"] = retained.candidate_category
    checks = {
        "historical_rows_and_schema_match": prepared.x.index.equals(ref_x.index)
            and list(prepared.x) == list(ref_x),
        "historical_target_match": same_frame(prepared.y.to_frame("target"), ref_y.to_frame("target")),
        "historical_groups_match": same_frame(prepared.groups.to_frame("group"), ref_groups.to_frame("group")),
        "existing_categories_reproduced": same_frame(prepared.x[["Rock_type"]],
            retained.historical_category.to_frame("Rock_type")),
        "only_rock_type_changed_vs_metadata_candidate": changed_columns(prepared.x, hypothetical) == ["Rock_type"],
        "missing_labels_remain_unknown": bool(table.loc[table.review_state.eq("missing_or_unreported"),
            "candidate_category"].eq("unknown").all()),
    }
    counts = (retained.groupby(["source_dataset", "reported_rock", "historical_category",
                                "candidate_category", "review_state"], dropna=False)
              .size().rename("rows").reset_index())
    summary = (retained.groupby(["source_dataset", "candidate_category"], dropna=False)
               .size().rename("rows").reset_index())
    if file_sha256(path) != snapshot["data_sha256"] or verify_snapshot(candidate_folder) != snapshot:
        raise ValueError("Candidate changed during audit")
    report = {
        "scope": "candidate_lithology_review_no_fits", "state": "passed" if all(checks.values()) else "review_required",
        "rock_policy": ROCK_POLICY, "candidate_version": snapshot["version_id"],
        "historical_prepared_id": prepared_folder.name, "checks": checks,
        "rows": len(table), "prepared_rows": len(retained), "predictors": len(hypothetical.columns),
        "changed_prepared_rock_rows": int(retained.historical_category.ne(retained.candidate_category).sum()),
        "prepared_mapping_counts": summary.to_dict("records"),
        "prepared_review_states": {str(k): int(v) for k, v in retained.review_state.value_counts().items()},
        "fits": 0, "production_changed": False, "training_admission_authorized": False,
        "limitations": ["Taxonomy is a candidate model grouping, not formal petrographic classification",
                        "Unreported and ambiguous labels are not inferred from chemistry",
                        "No fitted encoder, estimator or new partition evaluated",
                        "Full preparation/inference policy binding remains pending"],
    }
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        folder = Path(temp) / destination.name
        folder.mkdir()
        table.rename_axis("frozen_row").to_csv(folder / "all_rows.csv")
        counts.to_csv(folder / "prepared_mapping.csv", index=False)
        summary.to_csv(folder / "prepared_summary.csv", index=False)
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
    folder, report = audit(args.candidate, args.prepared, RESULTS_DIR / "model_1/diagnostics/lithology_review")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "passed" else 10


if __name__ == "__main__":
    raise SystemExit(main())
