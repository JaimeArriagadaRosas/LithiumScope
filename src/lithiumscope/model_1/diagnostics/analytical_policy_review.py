"""Materialize and compare a research-only analytical candidate; no estimator fits."""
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
from lithiumscope.datasets.management.snapshots import materialize_snapshot, verify_snapshot
from lithiumscope.datasets.validation.chemistry.primary_overlay import overlay_reviewed_assays, QC_POLICY
from lithiumscope.model_1.diagnostics.data_lifecycle import CANDIDATE, _parity, same_frame
from lithiumscope.model_1.diagnostics.primary_qc import DATA_SHA, WORKBOOK_SHA, WORKBOOK, read_primary, crosswalk
from lithiumscope.model_1.preparation.policy import ANALYTICAL_POLICY, CANDIDATE_POLICY
from lithiumscope.model_1.preparation.training_data import prepare_training_data


def build(candidate_folder, workbook, root):
    source = verify_snapshot(candidate_folder)
    if source["data_sha256"] != DATA_SHA or file_sha256(workbook) != WORKBOOK_SHA:
        raise ValueError("Reviewed metadata and workbook required")

    def transform(inputs, output):
        raw = pd.read_csv(inputs["metadata"], dtype=str, keep_default_na=False, encoding="utf-8")
        numeric = pd.read_csv(inputs["metadata"], dtype={"source_unique_id": str},
                              low_memory=False, encoding="utf-8")
        records = crosswalk(numeric, read_primary(inputs["workbook"]))
        updated, decisions = overlay_reviewed_assays(raw, records, WORKBOOK_SHA)
        if len(decisions) != 20 or sum(d["mgo_marker_restored"] for d in decisions) != 9:
            raise ValueError("Reviewed analytical counts changed")
        updated.to_csv(output, index=False, encoding="utf-8", lineterminator="\n")
        readback = pd.read_csv(output, dtype=str, keep_default_na=False, encoding="utf-8")
        pd.testing.assert_frame_equal(updated, readback)
        (output.parent / "primary_decisions.json").write_text(
            json.dumps(decisions, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")

    # Explicit revision includes all transformation modules, including the workbook parser.
    from lithiumscope.datasets.validation.chemistry import primary_overlay, analytical_balance
    from lithiumscope.model_1.diagnostics import primary_qc
    from importlib.metadata import version
    revision = ":".join(["m1-analytical-overlay-v1", version("pandas"), version("openpyxl"),
                         *[file_sha256(Path(module.__file__)) for module in
                           (primary_overlay, analytical_balance, primary_qc)], file_sha256(Path(__file__))])
    built = materialize_snapshot(root, {"metadata": candidate_folder / "dataset.csv", "workbook": workbook},
                                policy={"qc_policy": QC_POLICY, "preparation_policy": ANALYTICAL_POLICY,
                                        "training_admission_authorized": False}, transform_revision=revision,
                                transform=transform)
    if verify_snapshot(candidate_folder) != source or file_sha256(workbook) != WORKBOOK_SHA:
        raise ValueError("Reviewed sources changed")
    return built


def audit(candidate_folder, workbook, snapshot_root, output_root):
    built = build(candidate_folder, workbook, snapshot_root)
    sealed = verify_snapshot(built.directory)
    baseline = prepare_training_data(candidate_folder / "dataset.csv", preparation_policy=CANDIDATE_POLICY)
    proposed = prepare_training_data(built.data_path, preparation_policy=ANALYTICAL_POLICY)
    decisions = json.loads((built.directory / "primary_decisions.json").read_text(encoding="utf-8"))
    censored = {d["frozen_row"] for d in decisions if d["mgo_marker_restored"]}
    added = sorted(set(proposed.x.index) - set(baseline.x.index))
    removed = sorted(set(baseline.x.index) - set(proposed.x.index))
    common = baseline.x.index.intersection(proposed.x.index)
    retained_censored = sorted(censored & set(common))
    stable = common.difference(retained_censored, sort=False)
    changed = [name for name in baseline.x if not same_frame(
        baseline.x.loc[common, [name]], proposed.x.loc[common, [name]])]
    checks = {
        "same_raw_rows": baseline.raw_frame.index.equals(proposed.raw_frame.index),
        "three_quantified_recoveries": added == [3749, 3750, 3751],
        "no_retained_rows_removed": not removed,
        "two_censored_exclusions_preserved": not ({3747, 3748} & set(proposed.x.index)),
        "same_predictor_columns": list(baseline.x) == list(proposed.x),
        "same_common_target": same_frame(baseline.y.loc[common].to_frame("target"),
                                         proposed.y.loc[common].to_frame("target")),
        "same_common_spatial_groups": same_frame(baseline.groups.loc[common].to_frame("group"),
                                                proposed.groups.loc[common].to_frame("group")),
        "no_unreviewed_predictor_changes": same_frame(baseline.x.loc[stable], proposed.x.loc[stable]),
        "only_mgo_and_derived_changes": set(changed) == {"MgO", "Mg_Number"},
        "seven_retained_mgo_values_now_missing": len(retained_censored) == 7 and
            bool(proposed.x.loc[retained_censored, "MgO"].isna().all()),
        "historical_balance_preserved": same_frame(baseline.raw_frame[["SUM (no water)"]],
                                                  proposed.raw_frame[["SUM (no water)"]]),
        "inference_parity": _parity(proposed),
    }
    if verify_snapshot(built.directory) != sealed:
        raise ValueError("Analytical snapshot changed")
    report = {"scope": "research_only_analytical_preparation_no_fits",
              "state": "passed" if all(checks.values()) else "review_required",
              "candidate_version": built.version_id, "candidate_directory": str(built.directory),
              "data_sha256": sealed["data_sha256"], "checks": checks,
              "baseline_rows": len(baseline.x), "candidate_rows": len(proposed.x),
              "predictors": len(proposed.x.columns), "groups": int(proposed.groups.nunique()),
              "added_rows": added, "removed_rows": removed,
              "retained_censored_rows": retained_censored, "changed_common_predictors": changed,
              "fits": 0, "production_changed": False, "training_admission_authorized": False,
              "limitations": ["Inclusive QC for verified quantified Macusani rows only",
                              "Two censored rejected samples remain excluded",
                              "Unreviewed sources retain historical QC; not certified",
                              "No new partition or fitted estimator; no training authorization"]}
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        folder = Path(temp) / destination.name
        folder.mkdir()
        pd.DataFrame(decisions).to_csv(folder / "primary_decisions.csv", index=False)
        proposed.audit.exclusions_frame().to_csv(folder / "exclusions.csv", index=False)
        pd.DataFrame(proposed.audit.censoring).to_csv(folder / "censoring.csv", index=False)
        (folder / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        artifacts = {p.name: file_sha256(p) for p in sorted(folder.iterdir())}
        (folder / "manifest.json").write_text(json.dumps({"artifacts": artifacts}, indent=2), encoding="utf-8")
        folder.rename(destination)
    return destination, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "metadata" / CANDIDATE)
    parser.add_argument("--workbook", type=Path, default=PROJECT_ROOT / "data/raw/model_1/primary_sources/macusani" / WORKBOOK)
    args = parser.parse_args()
    folder, report = audit(args.candidate, args.workbook, candidate_root("model_1", RESULTS_DIR) / "analytical",
                           RESULTS_DIR / "model_1/diagnostics/analytical_policy_review")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "passed" else 10


if __name__ == "__main__":
    raise SystemExit(main())
