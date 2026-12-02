"""Audit the reviewed Macusani workbook against the sealed M1 metadata candidate."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import pandas as pd

from lithiumscope.datasets.management.candidate_paths import candidate_root
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.datasets.management.snapshots import verify_snapshot
from lithiumscope.datasets.validation.chemistry.analytical_balance import compare_reported_balance
from lithiumscope.datasets.validation.contracts import MAJOR_OXIDES
from lithiumscope.model_1.diagnostics.data_lifecycle import CANDIDATE

WORKBOOK_SHA = "ee8a26efb260015035930bc5199e4f94fd078b8dabccfd839aaeec9305ba1666"
DATA_SHA = "7bee44de5c8e247d248e17eab1cfd2e2caab4bff63e2a7b8dc50c1c50a31cfd5"
WORKBOOK = "3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx"
PUBLICATION = "[30009]"
RECONCILIATION_TOLERANCE_WT = 0.01
LOWER, UPPER = 94.0, 102.0


def validate_primary_methods(methods):
    """Locate the real named columns, including workbooks with spacer columns."""
    headers = [str(value).strip() for value in methods.iloc[4]]
    names = ("METHOD CODE", "PARAMETER", "TECHNIQUE")
    if any(headers.count(name) != 1 for name in names):
        raise ValueError("Missing or ambiguous primary method headers")
    positions = [headers.index(name) for name in names]
    method_rows = methods.iloc[6:, positions].values.tolist()
    for code, parameter, technique in [(1, name, "XRF") for name in MAJOR_OXIDES] + [
            (2, "LOI", "IGN"), (8, "Total", "CALC"), (3, "Li", "ICP-MS")]:
        matches = [str(r[2]).strip() for r in method_rows
                   if r[0] == code and str(r[1]).strip() == parameter]
        if matches != [technique]:
            raise ValueError("Primary method metadata mismatch: " + parameter)


def read_primary(path):
    sheets = pd.read_excel(path, sheet_name=["2 Samples", "3 Data", "4 Primary Analytical Metadata"],
                           header=None, dtype=object, keep_default_na=False, engine="openpyxl")
    samples, assays, methods = (sheets[name] for name in
                               ("2 Samples", "3 Data", "4 Primary Analytical Metadata"))
    fields = [*MAJOR_OXIDES, "LOI", "Total", "Li"]
    if list(assays.iloc[1, 8:21]) != fields:
        raise ValueError("Unexpected primary assay headers")
    if list(assays.iloc[2, 8:21]) != [1] * 10 + [2, 8, 3]:
        raise ValueError("Unexpected primary analytical method codes")
    if list(assays.iloc[3, 8:21]) != ["WT%"] * 12 + ["μg/g"]:
        raise ValueError("Unexpected primary measurement units")
    if list(samples.iloc[4, [0, 2, 3, 6, 7]]) != ["SAMPLE NAME", "LATITUDE", "LONGITUDE", "LITHOLOGY", "age"]:
        raise ValueError("Unexpected sample metadata headers")
    validate_primary_methods(methods)
    # Verified workbook-specific layout. Ignore template/footer rows, not assays.
    sample_rows = samples.iloc[7:].loc[samples.iloc[7:, 0].astype(str).str.startswith("2021-MAC-")]
    assay_rows = assays.iloc[6:].loc[assays.iloc[6:, 0].astype(str).str.startswith("2021-MAC-")]
    meta = sample_rows.iloc[:, [0, 2, 3, 6, 7]].copy()
    meta.columns = ["sample", "latitude", "longitude", "lithology", "age"]
    data = assay_rows.iloc[:, [0, 2, *range(8, 21)]].copy()
    data.columns = ["sample", "material", *fields]
    if len(meta) != 29 or len(data) != 29:
        raise ValueError("Unexpected primary cohort size")
    merged = meta.merge(data, on="sample", validate="one_to_one")
    if len(merged) != 29 or not merged.material.str.strip().str.casefold().eq("whole rock").all():
        raise ValueError("Primary sample/material identity mismatch")
    return merged.set_index("sample")


def crosswalk(candidate, primary):
    selected = candidate.loc[candidate.source_dataset.eq("GEOROC") &
                             candidate.source_publication.eq(PUBLICATION)].copy()
    if len(selected) != 20 or not selected.source_metadata_match_state.eq("unique").all():
        raise ValueError("Unexpected reviewed Macusani cohort")
    if selected.source_unique_id.isna().any() or selected.source_unique_id.duplicated().any():
        raise ValueError("Missing/duplicate source identity")
    records = []
    used = set()
    for index, row in selected.iterrows():
        sample = str(row.source_sample).strip().removeprefix("s ").strip()
        if sample in used or sample not in primary.index:
            raise ValueError("Unresolved or reused primary sample: " + sample)
        used.add(sample)
        source = primary.loc[sample]
        identity = all(math.isclose(float(row[old]), float(source[new]), rel_tol=0, abs_tol=tol)
                       for old, new, tol in [("Li_icpms", "Li", 1e-8),
                                             ("Latitude", "latitude", 1e-8),
                                             ("Longitude", "longitude", 1e-8)])
        basis = (str(row.Fe_total_provenance) == "FEOT_CONVERTED_TO_FE2O3T"
                 and str(row.Sample_type).strip().upper() == "WHOLE ROCK")
        balance = compare_reported_balance(row, source, lower=LOWER, upper=UPPER,
                                            tolerance=RECONCILIATION_TOLERANCE_WT,
                                            identity_verified=identity, basis_verified=basis)
        records.append({"frozen_row": int(index), "sample": sample,
                        "source_unique_id": str(row.source_unique_id), "Li_ppm": float(source.Li),
                        "latitude": float(source.latitude), "longitude": float(source.longitude),
                        "identity_verified": identity, "basis_reviewed": basis,
                        "primary_lithology": str(source.lithology), "primary_age": str(source.age),
                        "primary_major_raw": {name: str(source[name]) for name in MAJOR_OXIDES},
                        "primary_li_method": "ICP-MS", "primary_major_method": "XRF",
                        "primary_loi_method": "IGN", **balance})
    return records


def audit(candidate_folder, workbook, output_root):
    snapshot = verify_snapshot(candidate_folder)
    if snapshot["data_sha256"] != DATA_SHA or file_sha256(workbook) != WORKBOOK_SHA:
        raise ValueError("Inputs differ from reviewed candidate/workbook")
    data = pd.read_csv(candidate_folder / "dataset.csv", dtype={"source_unique_id": str},
                       encoding="utf-8", low_memory=False)
    primary = read_primary(workbook)
    rows = crosswalk(data, primary)
    if verify_snapshot(candidate_folder) != snapshot or file_sha256(workbook) != WORKBOOK_SHA:
        raise ValueError("Inputs changed during audit")
    report = {
        "scope": "primary_analytical_balance_review_only", "state": "review_complete",
        "candidate_version": snapshot["version_id"], "workbook_sha256": WORKBOOK_SHA,
        "publication": PUBLICATION, "primary_rows": len(primary), "matched_rows": len(rows),
        "verified_identities": sum(row["identity_verified"] for row in rows),
        "balance_review_issues": sum(bool(row["issues"]) for row in rows),
        "historical_pass": sum(row["historical_pass"] for row in rows),
        "reported_total_in_bounds": sum(row["reported_total_in_bounds"] for row in rows),
        "excluded_with_reported_total_in_bounds": sum(row["requires_qc_policy_review"] for row in rows),
        "rows_with_primary_censored_components": sum(bool(row["primary_censored_components"]) for row in rows),
        "retained_rows_with_historical_zero_for_censored": sum(
            row["historical_pass"] and bool(row["historical_zero_for_censored"]) for row in rows),
        "excluded_rows_with_historical_zero_for_censored": sum(
            not row["historical_pass"] and bool(row["historical_zero_for_censored"]) for row in rows),
        "reconciliation_tolerance_wt_pct": RECONCILIATION_TOLERANCE_WT,
        "reference_bounds_wt_pct": [LOWER, UPPER], "fits": 0,
        "training_admission_authorized": False, "production_changed": False,
        "limitations": ["Inclusive reported total not interchangeable with anhydrous sum",
                        "Censored primary values are not measured zeros",
                        "No detection limit inferred; no oxide renormalization",
                        "Primary study overlaps GEOROC; not independent holdout",
                        "Tolerance for export reconciliation only, not measurement uncertainty"],
    }
    if report["balance_review_issues"] or report["verified_identities"] != len(rows):
        report["state"] = "review_required"
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        folder = Path(temp) / destination.name
        folder.mkdir()
        (folder / "crosswalk.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        pd.DataFrame([{k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v
                       for k, v in row.items()} for row in rows]).to_csv(folder / "crosswalk.csv", index=False)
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
    folder, report = audit(args.candidate, args.workbook,
                           RESULTS_DIR / "model_1/diagnostics/primary_qc")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "review_complete" else 10


if __name__ == "__main__":
    raise SystemExit(main())
