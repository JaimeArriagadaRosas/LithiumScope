"""B11: paired deterministic preparation and inference audit; no model fits."""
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
from lithiumscope.datasets.management.sources.local import local_training_source
from lithiumscope.model_1.preparation.training_data import prepare_training_data
from lithiumscope.model_1.preparation.prediction_data import prepare_prediction_data

CANDIDATE = "10ba552ad7e7fa580968319b9483070fffc43c8a278e13e029256bcb896d46a5"
PREPARED = "bc17c86c78842c3bfde092a3cf0ce91e2fb01b347d13941a56057c15459aff1f"


def same_frame(left, right):
    """Compare values and missingness, allowing only tiny numeric roundoff."""
    try:
        pd.testing.assert_frame_equal(left, right, check_dtype=False,
                                      check_exact=False, rtol=1e-12, atol=1e-12)
    except AssertionError:
        return False
    return True


def changed_columns(left, right):
    if not left.index.equals(right.index) or list(left.columns) != list(right.columns):
        raise ValueError("Matrices must align by row and column before comparison")
    return [name for name in left if not same_frame(left[[name]], right[[name]])]


def prepared_reference(folder, frozen_sha):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if (manifest["state"] != "complete" or manifest["identity"] != folder.name
            or manifest["source_sha256"] != frozen_sha):
        raise ValueError("Historical preparation identity mismatch")
    for name in ("prepared.json", "row_audit.csv"):
        if file_sha256(folder / name) != manifest["artifacts"][name]:
            raise ValueError("Historical preparation hash mismatch: " + name)
    payload = json.loads((folder / "prepared.json").read_text(encoding="utf-8"))
    index = pd.Index([int(value) for value in payload["row_ids"]])
    if not index.is_unique:
        raise ValueError("Historical preparation row identities not unique")
    x = pd.DataFrame(payload["values"], columns=payload["columns"], index=index)
    return x, pd.Series(payload["target"], index=index), pd.Series(payload["groups"], index=index)


def _parity(prepared):
    raw = prepared.raw_frame.loc[prepared.x.index].copy()
    predicted = prepare_prediction_data(raw, "common", prepared.schema)
    return same_frame(prepared.x, predicted)


def _counts(prepared):
    table = prepared.raw_frame.loc[prepared.x.index, ["source_dataset", "Rock_type"]].copy()
    table["reported_rock"] = table.Rock_type.astype("string").fillna("(missing)")
    table["normalized_rock"] = prepared.x.Rock_type.astype("string").fillna("(missing)")
    return (table.groupby(["source_dataset", "reported_rock", "normalized_rock"],
                          dropna=False).size().rename("rows").reset_index())


def _exclusions(prepared):
    frame = prepared.audit.exclusions_frame()
    # Source row hashes include the input digest; compare by frozen position instead.
    return frame.drop(columns=["source_row_id"]).reset_index(drop=True)


def compare_preparation(frozen, candidate, reference):
    ref_x, ref_y, ref_groups = reference
    aligned = frozen.x.index.equals(candidate.x.index) and list(frozen.x) == list(candidate.x)
    changed = changed_columns(frozen.x, candidate.x) if aligned else None
    checks = {
        "historical_matrix_reproduced": same_frame(frozen.x, ref_x),
        "historical_target_reproduced": same_frame(frozen.y.to_frame("target"), ref_y.to_frame("target")),
        "historical_groups_reproduced": same_frame(frozen.groups.to_frame("group"), ref_groups.to_frame("group")),
        "same_rows_and_predictor_schema": aligned and frozen.schema == candidate.schema,
        "same_target": same_frame(frozen.y.to_frame("target"), candidate.y.to_frame("target")),
        "same_spatial_groups": same_frame(frozen.groups.to_frame("group"), candidate.groups.to_frame("group")),
        "same_exclusions": same_frame(_exclusions(frozen), _exclusions(candidate)),
        "only_rock_type_changed": changed == ["Rock_type"],
        "frozen_inference_parity": _parity(frozen),
        "candidate_inference_parity": _parity(candidate),
        "provenance_not_predictive": not any(
            name.startswith("source_") or name in {"Location", "Geochemistry Reference", frozen.target}
            for name in candidate.x),
    }
    return checks, changed


def audit(candidate_folder, prepared_folder, *, output_root):
    frozen_path = local_training_source("model_1")
    snapshot = verify_snapshot(candidate_folder)
    digest = file_sha256(frozen_path)
    if snapshot["identity"]["sources"]["frozen"] != digest:
        raise ValueError("Candidate does not derive from configured frozen source")
    reference = prepared_reference(prepared_folder, digest)
    candidate_path = candidate_folder / "dataset.csv"
    # Both paths are explicit: never activate candidate or call training entrypoints.
    frozen = prepare_training_data(frozen_path)
    candidate = prepare_training_data(candidate_path)
    checks, changed = compare_preparation(frozen, candidate, reference)
    if file_sha256(frozen_path) != digest or file_sha256(candidate_path) != snapshot["data_sha256"]:
        raise ValueError("Inputs changed during audit")
    if verify_snapshot(candidate_folder) != snapshot:
        raise ValueError("Candidate snapshot changed during audit")
    report = {
        "schema_version": 1, "scope": "paired_preparation_no_fits",
        "state": "passed" if all(checks.values()) else "review_required",
        "candidate_version": snapshot["version_id"], "frozen_sha256": digest,
        "candidate_sha256": snapshot["data_sha256"], "historical_prepared_id": prepared_folder.name,
        "fits": 0, "production_changed": False, "checks": checks,
        "frozen_rows": len(frozen.x), "candidate_rows": len(candidate.x),
        "predictors": list(candidate.x), "changed_predictors": changed,
        "limitations": ["No fitted estimator or encoder evaluated",
                        "Historical spatial groups compared; no new fold assignments",
                        "Original-source reconciliation and method review remain separate",
                        "No independent validation or scientific acceptance"],
    }
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as stage:
        folder = Path(stage) / destination.name
        folder.mkdir()
        for label, prepared in (("frozen", frozen), ("candidate", candidate)):
            prepared.audit.to_frame().to_csv(folder / f"{label}_stages.csv", index=False)
            pd.DataFrame(prepared.audit.column_records).to_csv(folder / f"{label}_fields.csv", index=False)
            _exclusions(prepared).to_csv(folder / f"{label}_exclusions.csv", index=False)
            _counts(prepared).to_csv(folder / f"{label}_rock_mapping.csv", index=False)
        (folder / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        artifacts = {path.name: file_sha256(path) for path in sorted(folder.iterdir())}
        (folder / "manifest.json").write_text(json.dumps({"artifacts": artifacts}, indent=2), encoding="utf-8")
        folder.rename(destination)
    return destination, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "metadata" / CANDIDATE)
    parser.add_argument("--prepared", type=Path, default=PROJECT_ROOT / "data/processed/model_1/prepared_versions" / PREPARED)
    args = parser.parse_args()
    folder, report = audit(args.candidate, args.prepared, output_root=RESULTS_DIR / "model_1/diagnostics/data_lifecycle")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "passed" else 10


if __name__ == "__main__":
    raise SystemExit(main())
