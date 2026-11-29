"""Conservative reviewed-assay overlay; no target or historical total changes."""
from __future__ import annotations

import math

import pandas as pd

QC_POLICY = "reviewed_inclusive_quantified_v1"
BALANCE_COLUMN = "source_qc_effective_balance"
EVIDENCE_FIELDS = (BALANCE_COLUMN, "source_qc_balance_basis", "source_qc_primary_total",
                   "source_qc_primary_loi", "source_qc_primary_mgo_raw",
                   "source_qc_historical_mgo_raw", "source_qc_primary_workbook_sha256")


def overlay_reviewed_assays(frame, records, workbook_sha):
    """Keep all rows; apply only exact reconciled primary evidence.

    For unquantified MgO, restore the analytical marker (canonical bdl), not
    an assumed limit. Inclusive balance is used only for quantified records.
    All other rows retain the historical QC rule, not a certified dry basis.
    """
    if not frame.index.is_unique or not frame.columns.is_unique or set(EVIDENCE_FIELDS) & set(frame):
        raise ValueError("Ambiguous or already overlaid dataset")
    if len(workbook_sha) != 64 or any(c not in "0123456789abcdef" for c in workbook_sha):
        raise ValueError("Workbook hash required")
    result = frame.copy()
    result[BALANCE_COLUMN] = result["SUM (no water)"].copy()
    result["source_qc_balance_basis"] = "historical_sum_no_water"
    for field in EVIDENCE_FIELDS[2:]:
        result[field] = ""
    seen = set()
    decisions = []
    for record in records:
        index = record["frozen_row"]
        if index in seen or index not in frame.index:
            raise ValueError("Duplicate or missing reviewed row")
        seen.add(index)
        row = frame.loc[index]
        if (row["source_dataset"] != "GEOROC" or row["source_publication"] != "[30009]"
                or str(row["source_unique_id"]) != record["source_unique_id"]
                or str(row["source_sample"]).strip().removeprefix("s ").strip() != record["sample"]
                or not record["identity_verified"] or not record["basis_reviewed"] or record["issues"]):
            raise ValueError("Unverified primary assay identity or balance")
        if not math.isclose(float(row["SUM (no water)"]), record["historical_sum"], rel_tol=0, abs_tol=1e-8):
            raise ValueError("Historical balance differs from reviewed assay")
        if not math.isclose(float(row["Li_icpms"]), record["Li_ppm"], rel_tol=0, abs_tol=1e-8):
            raise ValueError("Primary Li identity differs")
        for column in ("Latitude", "Longitude"):
            if not math.isclose(float(row[column]), record[column.lower()], rel_tol=0, abs_tol=1e-8):
                raise ValueError("Primary coordinates differ")
        censored = record["primary_censored_components"]
        if censored not in ([], ["MgO"]):
            raise ValueError("Unsupported primary censoring pattern")
        result.loc[index, list(EVIDENCE_FIELDS[2:])] = [
            str(record["reported_total"]), str(record["reported_loi"]), record["primary_major_raw"]["MgO"],
            str(row["MgO"]), workbook_sha]
        if censored:
            if record["historical_zero_for_censored"] != ["MgO"] or float(row["MgO"]) != 0.0:
                raise ValueError("Reviewed censoring does not match historical zero")
            result.loc[index, "MgO"] = "bdl"
            result.loc[index, "source_qc_balance_basis"] = "historical_sum_censored_primary_review"
        else:
            if record["state"] != "reconciled_reported_balance":
                raise ValueError("Unreconciled quantified primary balance")
            result.loc[index, BALANCE_COLUMN] = str(record["reported_total"])
            result.loc[index, "source_qc_balance_basis"] = "primary_inclusive_quantified"
        decisions.append({"frozen_row": int(index), "sample": record["sample"],
                          "source_unique_id": record["source_unique_id"],
                          "historical_balance": record["historical_sum"],
                          "primary_total": record["reported_total"],
                          "effective_balance": float(result.at[index, BALANCE_COLUMN]),
                          "balance_basis": result.at[index, "source_qc_balance_basis"],
                          "mgo_marker_restored": bool(censored),
                          "historical_mgo": str(row["MgO"]),
                          "primary_mgo_raw": record["primary_major_raw"]["MgO"],
                          "training_admission_authorized": False})
    untouched = [name for name in frame if name != "MgO"]
    pd.testing.assert_frame_equal(result[untouched], frame[untouched])
    changed = result.MgO.ne(frame.MgO)
    if set(result.index[changed]) != {d["frozen_row"] for d in decisions if d["mgo_marker_restored"]}:
        raise ValueError("Unexpected MgO changes")
    return result, decisions
