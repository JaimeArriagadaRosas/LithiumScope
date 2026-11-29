from __future__ import annotations

from typing import Iterable
from itertools import combinations

import numpy as np
import pandas as pd


GEOROC_ALIASES: dict[str, tuple[str, ...]] = {
    "source_unique_id": ("UNIQUE_ID", "UNIQUE ID"),
    "source_publication": ("CITATIONS", "REFERENCE", "PUBLICATION"),
    "source_tectonic_setting": ("TECTONIC SETTING",),
    "source_location": ("LOCATION",),
    "source_rock_class": ("ROCK CLASS",),
    "source_location_comment": ("LOCATION COMMENT",),
    "source_rock_texture": ("ROCK TEXTURE",),
    "source_alteration": ("ALTERATION",),
    "source_loi_raw": ("LOI(WT%)", "LOI (WT%)"),
    "source_water_total_raw": ("H2OT(WT%)", "H2OT (WT%)"),
    "source_volatiles_raw": ("VOLATILES(WT%)", "VOLATILES (WT%)"),
    "source_sample": (
        "SAMPLE NAME", "SAMPLE", "SAMPLE_ID",
        "SAMPLE ID",
    ),
    "Sample_type": (
        "TYPE OF MATERIAL", "SAMPLE TYPE", "MATERIAL",
    ),
    "Rock_type": (
        "ROCK NAME", "ROCK TYPE", "ROCK_NAME",
    ),
    "Longitude": (
        "LONGITUDE", "LONGITUDE (X)", "LON",
    ),
    "Longitude_min": (
        "LONGITUDE MIN", "LONGITUDE MIN.", "LONG MIN",
    ),
    "Longitude_max": (
        "LONGITUDE MAX", "LONGITUDE MAX.", "LONG MAX",
    ),
    "Latitude": (
        "LATITUDE", "LATITUDE (Y)", "LAT",
    ),
    "Latitude_min": (
        "LATITUDE MIN", "LATITUDE MIN.", "LAT MIN",
    ),
    "Latitude_max": (
        "LATITUDE MAX", "LATITUDE MAX.", "LAT MAX",
    ),
    "Age (Ma)": ("AGE(MA)", "AGE (MA)", "AGE"),
    "SiO2": ("SIO2(WT%)", "SIO2 (WT%)", "SIO2"),
    "TiO2": ("TIO2(WT%)", "TIO2 (WT%)", "TIO2"),
    "Al2O3": ("AL2O3(WT%)", "AL2O3 (WT%)", "AL2O3"),
    "Fe2O3": (
        "FE2O3T(WT%)", "FE2O3T (WT%)",
        "FE2O3(WT%)", "FE2O3 (WT%)",
    ),
    "MnO": ("MNO(WT%)", "MNO (WT%)", "MNO"),
    "MgO": ("MGO(WT%)", "MGO (WT%)", "MGO"),
    "CaO": ("CAO(WT%)", "CAO (WT%)", "CAO"),
    "Na2O": ("NA2O(WT%)", "NA2O (WT%)", "NA2O"),
    "K2O": ("K2O(WT%)", "K2O (WT%)", "K2O"),
    "P2O5": ("P2O5(WT%)", "P2O5 (WT%)", "P2O5"),
    "Li_icpms": ("LI(PPM)", "LI (PPM)", "LI_PPM", "LI"),
    "Th_icpms": ("TH(PPM)", "TH (PPM)", "TH"),
    "U_icpms": ("U(PPM)", "U (PPM)", "U"),
    "Rb_icpms": ("RB(PPM)", "RB (PPM)", "RB"),
    "Cs_icpms": ("CS(PPM)", "CS (PPM)", "CS"),
    "Nb_icpms": ("NB(PPM)", "NB (PPM)", "NB"),
    "Ta_icpms": ("TA(PPM)", "TA (PPM)", "TA"),
    "Pb_icpms": ("PB(PPM)", "PB (PPM)", "PB"),
    "Ba_icpms": ("BA(PPM)", "BA (PPM)", "BA"),
    "Sr_icpms": ("SR(PPM)", "SR (PPM)", "SR"),
    "Zr_icpms": ("ZR(PPM)", "ZR (PPM)", "ZR"),
    "V_icpms": ("V(PPM)", "V (PPM)", "V"),
    "Hf_icpms": ("HF(PPM)", "HF (PPM)", "HF"),
}


MAJOR_OXIDES = (
    "SiO2", "TiO2", "Al2O3", "Fe2O3", "MnO",
    "MgO", "CaO", "Na2O", "K2O", "P2O5",
)


def _normalize(value: str) -> str:
    return "".join(
        character
        for character in value.strip().upper()
        if character not in {" ", "_", "-"}
    )


def infer_georoc_column_map(
    columns: Iterable[str],
) -> dict[str, str]:
    actual = {}
    for column in columns:
        name = str(column)
        key = _normalize(name)
        if key in actual:
            raise ValueError(f"Duplicate or ambiguous GEOROC header: {actual[key]!r}, {name!r}")
        actual[key] = name
    result: dict[str, str] = {}
    for target, aliases in GEOROC_ALIASES.items():
        for alias in aliases:
            match = actual.get(_normalize(alias))
            if match is not None:
                result[match] = target
                break
    return result


def ingestion_layout(paths, read_header, iron_total_mode):
    output_columns = []
    mappings = {}
    for path in paths:
        header = read_header(path)
        mapping = infer_georoc_column_map(header)
        if iron_total_mode == 'feot_equivalent':
            for source_column in header:
                if source_column.upper().replace(' ', '').replace('_', '') in {'FEOT(WT%)', 'FEOT'}:
                    mapping[source_column] = 'FeOT_total_as_FeO'
                    break
        mappings[path] = mapping
        for name in mapping.values():
            if name != 'FeOT_total_as_FeO' and name not in output_columns:
                output_columns.append(name)
    for name in ('Rock_type', 'Longitude', 'Latitude', 'Fe2O3', 'Fe_total_provenance', 'Sample_type_raw', 'Sample_material_code',
                 'Sample_material_batch_id', 'SUM (no water)', 'source_dataset', 'source_file', 'source_sample',
                 'source_row_position', 'source_li_unit', 'source_li_method', 'source_coordinate_crs', 'source_li_raw', 'source_feot_raw', 'source_fe2o3_raw'):
        if name not in output_columns:
            output_columns.append(name)

    return mappings, output_columns


def equivalent_numeric_aliases(columns):
    """Only compare overlapping measurement aliases; Fe species are not equivalent."""
    names = {_normalize(str(c)): str(c) for c in columns}
    groups = {}
    for target, aliases in GEOROC_ALIASES.items():
        if target == "Fe2O3" or not (target in MAJOR_OXIDES or target.endswith("_icpms") or target.startswith(("Longitude", "Latitude"))):
            continue
        matched = tuple(dict.fromkeys(names[_normalize(alias)] for alias in aliases if _normalize(alias) in names))
        if len(matched) > 1:
            groups[target] = matched
    return groups


def validate_alias_agreement(frame, groups):
    """Reject contradictory jointly reported values, never infer units or coalesce aliases."""
    missing = {"", "nan", "unknown", "na", "n/a", "none", "not reported", "<na>"}
    for target, columns in groups.items():
        for left, right in combinations(columns, 2):
            a = frame[left].astype("string").fillna("").str.strip().str.casefold()
            b = frame[right].astype("string").fillna("").str.strip().str.casefold()
            present = ~a.isin(missing) & ~b.isin(missing)
            x, y = pd.to_numeric(a, errors="coerce"), pd.to_numeric(b, errors="coerce")
            close = np.isclose(x.to_numpy(dtype=float, na_value=np.nan), y.to_numpy(dtype=float, na_value=np.nan),
                               rtol=1e-9, atol=1e-5 if target.startswith(("Longitude", "Latitude")) else 1e-9)
            conflict = present & a.ne(b) & ~close
            if conflict.any():
                rows = frame.index[conflict].tolist()[:5]
                raise ValueError(f"Conflicting GEOROC aliases for {target}: {left!r}, {right!r}; rows={rows}")
