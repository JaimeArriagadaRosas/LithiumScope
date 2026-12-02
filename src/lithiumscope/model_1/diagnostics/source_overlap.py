"""Read-only GEOROC reconciliation and cross-source name screening."""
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
from lithiumscope.model_1.diagnostics.data_lifecycle import CANDIDATE, PREPARED, prepared_reference
from lithiumscope.model_1.diagnostics.mamani_reconciliation import equivalent, FROZEN_SHA

HARMONIZED_SHA = "d2ff22fcf1a97e10b0674afa833bab273403f0f72c5bbb6bdf298c4f3bc96f03"


def reconcile_georoc_fields(harmonized, frozen):
    """Locate historical candidates, then compare every harmonized field."""
    if not set(harmonized.columns) <= set(frozen.columns):
        raise ValueError("Historical GEOROC fields missing")
    def key(row):
        return (row["source_sample"].strip(), round(float(row["Longitude"]), 5),
                round(float(row["Latitude"]), 5))
    groups = {}
    for index, row in harmonized.iterrows():
        groups.setdefault(key(row), []).append(index)
    represented = set()
    links = []
    for index, row in frozen.iterrows():
        candidates = groups.get(key(row), [])
        matches = [i for i in candidates if all(equivalent(harmonized.at[i, c], row[c])
                                                for c in harmonized)]
        represented.update(matches)
        links.append({"frozen_row": int(index), "candidate_positions": [int(i) for i in candidates],
                      "equivalent_positions": [int(i) for i in matches]})
    omitted = [{"harmonized_row": int(i), "sample": harmonized.at[i, "source_sample"],
                "target_reported": bool(harmonized.at[i, "Li_icpms"].strip()),
                "state": "unrepresented_review_required"}
               for i in harmonized.index if i not in represented]
    return links, omitted


def cross_source_pairs(frame, groups):
    """Name matches are review candidates, never proof of identity."""
    left = frame.loc[frame.source_dataset.eq("Mamani09 bootstrap")].copy()
    right = frame.loc[frame.source_dataset.eq("GEOROC")].copy()
    left["name"] = left.Sample.fillna("").str.strip().str.casefold()
    right["name"] = right.source_sample.fillna("").str.strip().str.removeprefix("s ").str.strip().str.casefold()
    left = left.rename(columns={"Geochemistry Reference": "mamani_reference"})
    pairs = left.loc[left.name.ne("")].reset_index().merge(
        right.loc[right.name.ne("")].reset_index(), on="name", suffixes=("_m", "_g"))
    records = []
    for row in pairs.itertuples(index=False):
        i, j = int(row.index_m), int(row.index_g)
        g1, g2 = groups.get(i), groups.get(j)
        records.append({"mamani_row": i, "georoc_row": j, "sample": row.name,
                        "mamani_group": g1, "georoc_group": g2,
                        "both_prepared": g1 is not None and g2 is not None,
                        "same_rounded_coordinates": bool(
                            round(row.Longitude_m, 5) == round(row.Longitude_g, 5)
                            and round(row.Latitude_m, 5) == round(row.Latitude_g, 5)),
                        "same_reported_li": bool(pd.notna(row.Li_icpms_m) and pd.notna(row.Li_icpms_g)
                                                 and abs(row.Li_icpms_m - row.Li_icpms_g) <= 1e-8),
                        "mamani_reference": str(row.mamani_reference),
                        "georoc_publication": str(row.source_publication_g),
                        "identity_certified": False})
    return records


def merged_group_count(groups, pairs):
    """What-if conservative grouping only, not an approved partition."""
    parent = {value: value for value in groups.values()}
    def root(value):
        while parent[value] != value:
            value = parent[value]
        return value
    for pair in pairs:
        if pair["both_prepared"]:
            left, right = root(pair["mamani_group"]), root(pair["georoc_group"])
            if left != right:
                a, b = sorted((left, right))
                parent[b] = a
    return len({root(value) for value in parent})


def audit(harmonized_path, candidate_folder, prepared_folder, output_root):
    frozen_path = local_training_source("model_1")
    if file_sha256(harmonized_path) != HARMONIZED_SHA or file_sha256(frozen_path) != FROZEN_SHA:
        raise ValueError("Historical source hash mismatch")
    snapshot = verify_snapshot(candidate_folder)
    if snapshot["identity"]["sources"]["frozen"] != FROZEN_SHA:
        raise ValueError("Metadata candidate source mismatch")
    _, _, groups = prepared_reference(prepared_folder, FROZEN_SHA)
    frozen = pd.read_csv(frozen_path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    harmonized = pd.read_csv(harmonized_path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    links, omitted = reconcile_georoc_fields(harmonized, frozen.loc[frozen.source_dataset.eq("GEOROC")])
    candidate = pd.read_csv(candidate_folder / "dataset.csv", low_memory=False, encoding="utf-8-sig")
    pairs = cross_source_pairs(candidate, groups.to_dict())
    if file_sha256(harmonized_path) != HARMONIZED_SHA or file_sha256(frozen_path) != FROZEN_SHA or verify_snapshot(candidate_folder) != snapshot:
        raise ValueError("Inputs changed during audit")
    report = {"scope": "historical_source_overlap_review_only",
              "state": "review_complete" if all(row["equivalent_positions"] for row in links) else "review_required",
              "harmonized_sha256": HARMONIZED_SHA, "frozen_sha256": FROZEN_SHA,
              "candidate_version": snapshot["version_id"], "historical_prepared_id": prepared_folder.name,
              "harmonized_rows": len(harmonized), "fields_compared": len(harmonized.columns),
              "historical_georoc_rows": len(links),
              "historical_georoc_matched": sum(bool(row["equivalent_positions"]) for row in links),
              "harmonized_unrepresented": len(omitted),
              "unrepresented_with_target": sum(row["target_reported"] for row in omitted),
              "cross_source_name_pairs": len(pairs),
              "name_pairs_same_rounded_coordinates": sum(row["same_rounded_coordinates"] for row in pairs),
              "name_pairs_same_reported_li": sum(row["same_reported_li"] for row in pairs),
              "name_pairs_both_prepared": sum(row["both_prepared"] for row in pairs),
              "historical_spatial_groups": int(groups.nunique()),
              "what_if_all_name_pairs_grouped": merged_group_count(groups.to_dict(), pairs),
              "fits": 0, "production_changed": False, "training_admission_authorized": False,
              "limitations": ["Name coincidence does not certify physical identity",
                              "Historical spatial groups are not fold assignments",
                              "What-if grouping is descriptive; no new partitions created",
                              "No samples removed or recovered; no independent validation"]}
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / ("audit_" + uuid4().hex)
    with TemporaryDirectory(dir=output_root, prefix=".build-") as temp:
        folder = Path(temp) / destination.name
        folder.mkdir()
        for name, payload in (("georoc_linkage.json", links), ("georoc_unrepresented.json", omitted),
                              ("cross_source_pairs.json", pairs), ("report.json", report)):
            (folder / name).write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        artifacts = {path.name: file_sha256(path) for path in sorted(folder.iterdir())}
        (folder / "manifest.json").write_text(json.dumps({"artifacts": artifacts}, indent=2), encoding="utf-8")
        folder.rename(destination)
    return destination, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harmonized", type=Path, default=PROJECT_ROOT / "data/interim/model_1/georoc_harmonized.csv")
    parser.add_argument("--candidate", type=Path, default=candidate_root("model_1", RESULTS_DIR) / "metadata" / CANDIDATE)
    parser.add_argument("--prepared", type=Path, default=PROJECT_ROOT / "data/processed/model_1/prepared_versions" / PREPARED)
    args = parser.parse_args()
    folder, report = audit(args.harmonized, args.candidate, args.prepared,
                           RESULTS_DIR / "model_1/diagnostics/source_overlap")
    print(json.dumps({"directory": str(folder), **report}, indent=2, ensure_ascii=False))
    return 0 if report["state"] == "review_complete" else 10


if __name__ == "__main__":
    raise SystemExit(main())
