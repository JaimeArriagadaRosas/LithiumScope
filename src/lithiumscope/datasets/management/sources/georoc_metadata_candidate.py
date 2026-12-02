"""Version a metadata-only M1 candidate from frozen observations and raw GEOROC.

No ingestion rebuild, no row removal/addition, no numerical changes, no fitting.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd
import numpy as np

from lithiumscope.datasets.management.candidate_paths import candidate_root
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT, RESULTS_DIR
from lithiumscope.datasets.adapters.georoc.metadata import reported_rock_label
from lithiumscope.datasets.management.snapshots import (
    dataset_implementation_revision, materialize_snapshot,
)
from lithiumscope.datasets.readers.georoc_raw_reader import detect_georoc_encoding

FROZEN_SHA = "94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94"
RAW_SHA = "40ee961450b55f708909e5f90ba3bbb686255d3595a16507fb7d09b66c5d104e"
PRIMARY_SHA = "04229216274be1480c26fbe168d3bf0a5e2beebf6c950e4380e5af1e1957948f"
KEYS = ["sample", "li", "lon", "lat"]
FIELDS = {
    "UNIQUE_ID": "source_unique_id",
    "CITATIONS": "source_publication",
    "ROCK CLASS": "source_rock_class",
    "LOCATION": "source_location",
    "TECTONIC SETTING": "source_tectonic_setting",
    "LOCATION COMMENT": "source_location_comment",
    "ROCK TEXTURE": "source_rock_texture",
    "ALTERATION": "source_alteration",
    "LOI(WT%)": "source_loi_raw",
    "H2OT(WT%)": "source_water_total_raw",
    "VOLATILES(WT%)": "source_volatiles_raw",
    "LI(PPM)": "source_li_raw",
}


def _number(values):
    return pd.to_numeric(values, errors="coerce").round(8)


def _key(frame, raw):
    if raw:
        result = pd.DataFrame({"sample": frame["SAMPLE NAME"].str.strip(),
                               "li": _number(frame["LI(PPM)"])})
        for label, axis in (("lon", "LONGITUDE"), ("lat", "LATITUDE")):
            low = pd.to_numeric(frame[axis + " MIN"], errors="coerce")
            high = pd.to_numeric(frame[axis + " MAX"], errors="coerce").fillna(low)
            result[label] = ((low + high) / 2).round(8)
    else:
        result = pd.DataFrame({"sample": frame.source_sample.str.strip(),
                               "li": _number(frame.Li_icpms),
                               "lon": _number(frame.Longitude),
                               "lat": _number(frame.Latitude)})
    return result


def reconcile(frozen, raw):
    required = set(FIELDS) | {"SAMPLE NAME", "LATITUDE MIN", "LATITUDE MAX",
                             "LONGITUDE MIN", "LONGITUDE MAX"}
    if not required <= set(raw):
        raise ValueError("GEOROC provenance schema incomplete")
    ids = raw.UNIQUE_ID.str.strip().str.replace(r"^([1-9][0-9]*)\.0+$", r"\1", regex=True)
    if ids.isna().any() or ids.eq("").any() or ids.duplicated().any():
        raise ValueError("Raw GEOROC identities missing or duplicated")
    right = _key(raw, True)
    right["source_position"] = np.arange(len(raw))
    right = right.dropna(subset=KEYS)
    right = right.loc[right["sample"].ne("")]
    left = _key(frozen.loc[frozen.source_dataset.eq("GEOROC")], False)
    left["frozen_row"] = left.index
    joined = left.merge(right, on=KEYS, how="left")
    records = []
    for index, group in joined.groupby("frozen_row", sort=True):
        candidates = group.source_position.dropna().astype(int).tolist()
        row = {"frozen_row": int(index), "matches": len(candidates),
               "match_state": "unique" if len(candidates) == 1 else
               "ambiguous" if candidates else "unmatched",
               "candidate_ids": ";".join(ids.iloc[candidates].tolist())}
        if len(candidates) == 1:
            position = candidates[0]
            row.update({target: raw.iloc[position][field] for field, target in FIELDS.items()})
            row.update(source_unique_id=ids.iloc[position], source_row_position=position,
                       source_li_unit="ppm", source_li_method="unknown",
                       source_coordinate_crs="unknown")
        records.append(row)
    if len(records) != len(left):
        raise ValueError("Reconciliation lost a frozen row")
    result = pd.DataFrame(records)
    unique = result.loc[result.match_state.eq("unique")]
    if not unique.empty and unique["source_unique_id"].duplicated().any():
        raise ValueError("Several frozen rows claim the same source observation")
    return result


def restore(frozen, linkage):
    result = frozen.copy()
    unique = linkage.loc[linkage.match_state.eq("unique")].set_index("frozen_row")
    metadata = list(FIELDS.values()) + ["source_row_position", "source_li_unit",
                                      "source_li_method", "source_coordinate_crs"]
    for name in metadata:
        if name in result and result[name].notna().any():
            raise ValueError(f"Existing populated provenance field requires explicit reconciliation: {name}")
        result[name] = pd.Series(pd.NA, index=result.index, dtype="string")
        if name in unique:
            result.loc[unique.index, name] = unique[name].astype("string")
    result["source_metadata_match_state"] = linkage.set_index("frozen_row").match_state.reindex(result.index)
    for target, source in (("Rock_type", "source_rock_class"), ("Location", "source_location"),
                           ("Geochemistry Reference", "source_publication")):
        blank = result[target].isna() | result[target].str.strip().eq("").fillna(False)
        positions = unique.index.intersection(result.index[blank])
        values = unique[source].reindex(positions)
        if target == "Rock_type":
            values = values.map(reported_rock_label)
        result.loc[positions, target] = values
    # Only the three declared historical metadata fields may change.
    untouched = [c for c in frozen if c not in {"Rock_type", "Location", "Geochemistry Reference"}]
    pd.testing.assert_frame_equal(result[untouched], frozen[untouched])
    return result


def bibliography(primary, raw):
    """Recover the original export footer and verify raw identities against it."""
    original = primary.loc[primary.UNIQUE_ID.notna()].copy()
    original["id"] = original.UNIQUE_ID.str.strip()
    filtered = raw.assign(id=raw.UNIQUE_ID.str.strip().str.replace(
        r"^([1-9][0-9]*)\.0+$", r"\1", regex=True))
    fields = ["CITATIONS", "ROCK CLASS", "LOCATION", "MATERIAL"]
    if original.id.duplicated().any() or filtered.id.duplicated().any():
        raise ValueError("Primary GEOROC identities are ambiguous")
    matched = filtered[["id", "LI(PPM)", *fields]].merge(
        original[["id", "LI(PPM)", *fields]], on="id", suffixes=("_raw", "_primary"),
        validate="one_to_one")
    if len(matched) != len(filtered):
        raise ValueError("Missing original GEOROC identities")
    for name in fields:
        if not matched[name + "_raw"].fillna("").eq(matched[name + "_primary"].fillna("")).all():
            raise ValueError(f"Primary provenance mismatch: {name}")
    a, b = (pd.to_numeric(matched["LI(PPM)" + suffix], errors="coerce")
            for suffix in ("_raw", "_primary"))
    if not np.isclose(a.to_numpy(float), b.to_numpy(float), rtol=1e-12,
                      atol=1e-12, equal_nan=True).all():
        raise ValueError("Primary lithium differs")
    records = {}
    for value in primary.loc[primary.UNIQUE_ID.isna(), "CITATIONS"].dropna():
        found = re.fullmatch(r"\[(\d+)\]\s+(.+)", value.strip())
        if not found:
            continue
        code, reference = found.groups()
        if code in records and records[code] != reference:
            raise ValueError("Contradictory citation footer")
        records[code] = reference
    return pd.DataFrame([{"citation_id": code, "reference": reference}
                         for code, reference in sorted(records.items())])


def build(frozen_path, raw_path, root, primary_path):
    if file_sha256(frozen_path) != FROZEN_SHA or file_sha256(raw_path) != RAW_SHA or file_sha256(primary_path) != PRIMARY_SHA:
        raise ValueError("Inputs differ from reviewed B07 sources")
    def transform(inputs, output):
        frozen = pd.read_csv(inputs["frozen"], dtype=str, encoding="utf-8-sig")
        raw = pd.read_csv(inputs["raw"], dtype=str, encoding=detect_georoc_encoding(inputs["raw"]))
        primary = pd.read_csv(inputs["primary"], dtype=str, encoding=detect_georoc_encoding(inputs["primary"]))
        citations = bibliography(primary, raw)
        citations.to_csv(output.parent / "bibliography.csv", index=False)
        linkage = reconcile(frozen, raw)
        counts = linkage.match_state.value_counts().to_dict()
        if counts != {"unique": 2982, "ambiguous": 4}:
            raise ValueError(f"Reviewed linkage cardinality changed: {counts}")
        candidate = restore(frozen, linkage)
        candidate.to_csv(output, index=False, encoding="utf-8")
        # Verify persisted strings, not a numerical reserialization.
        readback = pd.read_csv(output, dtype=str, encoding="utf-8")
        untouched = [c for c in frozen if c not in {"Rock_type", "Location", "Geochemistry Reference"}]
        pd.testing.assert_frame_equal(readback[untouched], frozen[untouched])
        linkage.to_csv(output.parent / "linkage.csv", index=False)
        evidence = {"state": "complete", "scope": "metadata_only_candidate",
                    "rows": len(candidate), "georoc_rows": len(linkage),
                    "match_counts": counts, "bibliography_entries": len(citations), "primary_ids_verified": len(raw), "fits": 0, "production_changed": False,
                    "numeric_values_changed": False, "row_membership_changed": False,
                    "predictive_metadata": ["Rock_type"],
                    "audit_only": ["Location", "Geochemistry Reference", *list(FIELDS.values())],
                    "restored_fields": {name: int((frozen[name].isna() & candidate[name].notna()).sum())
                                        for name in ("Rock_type", "Location", "Geochemistry Reference")},
                    "limitations": ["method unknown", "CRS unknown", "no QC recovery",
                                    "no age/Arc/Domain inference", "ambiguous records unassigned"]}
        (output.parent / "metadata_audit.json").write_text(
            json.dumps(evidence, indent=2, ensure_ascii=False), encoding="utf-8")
    return materialize_snapshot(root, {"frozen": frozen_path, "raw": raw_path, "primary": primary_path},
                                policy={"scope": "metadata_only", "frozen_sha256": FROZEN_SHA,
                                        "reviewed_raw_sha256": RAW_SHA, "primary_sha256": PRIMARY_SHA},
                                transform_revision=dataset_implementation_revision("m1-metadata-only-v2"),
                                transform=transform)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen", type=Path, default=PROJECT_ROOT / "data/processed/model_1/training_combined.csv")
    parser.add_argument("--raw", type=Path, default=PROJECT_ROOT / "data/raw/model_1/georoc/GEOROC_Andean_Arc_LithiumScope.csv")
    parser.add_argument("--primary", type=Path, default=None, help="Original export with citation footer")
    args = parser.parse_args()
    primary = args.primary or args.raw.with_name(args.raw.name + ".source")
    snapshot = build(args.frozen, args.raw, candidate_root("model_1", RESULTS_DIR) / "metadata", primary)
    print(json.dumps({"directory": str(snapshot.directory), "version_id": snapshot.version_id,
                      "reused": snapshot.reused, "fits": 0, "production_changed": False}))


if __name__ == "__main__":
    main()
