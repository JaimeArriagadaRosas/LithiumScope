"""Read-only historical Mamani reconciliation; no source activation or fitting."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.datasets.management.sources.local import local_training_source

RAW_SHA = "8aa9c04aa5ad3837ae70bc0e9f9c1e37b4012f0e293e47c1ffe855ee13c56d7a"
FROZEN_SHA = "94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94"
SOURCE = "Mamani09 bootstrap"
COORDINATES = ("Longitude (X)", "Latitude (Y)")


def key(row):
    """Historical key reproduced for audit only; never an admission rule."""
    return (str(row["Sample"]).strip(),
            *(round(float(row[name]), 5) if row[name] else None for name in COORDINATES))


def equivalent(left, right):
    if left == right:
        return True
    try:
        a, b = float(left), float(right)
    except (TypeError, ValueError):
        return False
    return math.isfinite(a) and math.isfinite(b) and math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)


def reconcile(raw, combined):
    if not raw.columns.is_unique or not combined.columns.is_unique or not raw.index.is_unique or not combined.index.is_unique:
        raise ValueError("Ambiguous row or field identities")
    if not set(raw.columns) <= set(combined.columns):
        raise ValueError("Historical integration lost original fields")
    groups = {}
    for index, row in raw.iterrows():
        groups.setdefault(key(row), []).append(index)
    represented = {}
    links = []
    for index, row in combined.iterrows():
        candidates = groups.get(key(row), [])
        matches = [i for i in candidates if all(equivalent(raw.at[i, field], row[field])
                                               for field in raw.columns)]
        for i in matches:
            represented.setdefault(i, []).append(index)
        links.append({"combined_row": int(index), "sample": row["Sample"],
                      "raw_candidates": [int(i) for i in candidates],
                      "equivalent_raw_rows": [int(i) for i in matches],
                      "state": "unique" if len(matches) == 1 else "identical_candidates" if matches else "unmatched"})
    decisions = []
    for sample_key, positions in groups.items():
        distinct = len(raw.loc[positions].drop_duplicates())
        different = [str(name) for name in raw if raw.loc[positions, name].nunique(dropna=False) > 1]
        for index in positions:
            mapped = represented.get(index, [])
            decisions.append({"raw_row": int(index), "sample": sample_key[0],
                              "group_size": len(positions), "distinct_payloads": distinct,
                              "differing_fields": different,
                              "historical_rows": [int(i) for i in mapped],
                              "target_reported": bool(raw.at[index, "Li_icpms"].strip()),
                              "state": "represented" if mapped else "unrepresented_review_required"})
    return links, decisions


def audit(raw_path, output_root):
    frozen_path = local_training_source("model_1")
    if file_sha256(raw_path) != RAW_SHA or file_sha256(frozen_path) != FROZEN_SHA:
        raise ValueError("Inputs differ from reviewed historical sources")
    raw = pd.read_csv(raw_path, dtype=str, encoding="cp1252", keep_default_na=False, low_memory=False)
    combined = pd.read_csv(frozen_path, dtype=str, encoding="utf-8-sig", keep_default_na=False, low_memory=False)
    combined = combined.loc[combined.source_dataset.eq(SOURCE)]
    links, decisions = reconcile(raw, combined)
    if file_sha256(raw_path) != RAW_SHA or file_sha256(frozen_path) != FROZEN_SHA:
        raise ValueError("Source changed during reconciliation")
    unmatched = [row for row in decisions if not row["historical_rows"]]
    report = {"scope": "historical_mamani_field_reconciliation_only",
              "state": "review_complete" if all(row["equivalent_raw_rows"] for row in links) else "review_required",
              "raw_sha256": RAW_SHA, "frozen_sha256": FROZEN_SHA, "raw_rows": len(raw),
              "historical_rows": len(combined), "original_fields_compared": len(raw.columns),
              "historical_rows_matched": sum(bool(row["equivalent_raw_rows"]) for row in links),
              "historical_rows_with_multiple_equivalent_candidates": sum(len(row["equivalent_raw_rows"]) > 1 for row in links),
              "raw_rows_unrepresented": len(unmatched),
              "unrepresented_with_target": sum(row["target_reported"] for row in unmatched),
              "unrepresented_positions": [row["raw_row"] for row in unmatched],
              "fits": 0, "production_changed": False, "training_admission_authorized": False,
              "limitations": ["Historical key is for retrospective audit, not physical identity",
                              "Numeric representation equivalence is not analytical uncertainty",
                              "Equivalent candidates cannot be individually assigned",
                              "Public mirror not certified equivalent to official OASIS",
                              "Distinct records may be replicates or conflicting assays; no automatic recovery"]}
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        folder = Path(temp) / destination.name
        folder.mkdir()
        for name, payload in (("linkage.json", links), ("raw_decisions.json", decisions), ("report.json", report)):
            (folder / name).write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        artifacts = {p.name: file_sha256(p) for p in sorted(folder.iterdir())}
        (folder / "manifest.json").write_text(json.dumps({"artifacts": artifacts}, indent=2), encoding="utf-8")
        folder.rename(destination)
    return destination, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=PROJECT_ROOT / "data/raw/model_1/Mamani09_Table_DR2.csv")
    args = parser.parse_args()
    folder, report = audit(args.raw, RESULTS_DIR / "model_1/diagnostics/mamani_reconciliation")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "review_complete" else 10


if __name__ == "__main__":
    raise SystemExit(main())
