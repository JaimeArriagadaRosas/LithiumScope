"""Conservative site screening: chemistry, material, provenance, domain and imagery."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree
from lithiumscope.core.scientific.spatial_audit import EARTH_RADIUS_M

ALIASES = {
    "sample_id": ("sample_id","source_sample","Sample","sample","Event"),
    "li_ppm": ("Li_icpms","li_ppm","Li [µg/g]","Li(PPM)"),
    "latitude": ("latitude","Latitude","Latitude (Y)"),
    "longitude": ("longitude","Longitude","Longitude (X)","Logintude (X)"),
    "material": ("material","Material","MATERIAL","rock_type","Rock Type","ROCK TYPE","Comment"),
    "method": ("method","li_method","analytical_method","METHOD"),
    "publication": ("publication","source_doi","doi","reference","REFERENCE"),
    "coordinate_accuracy_m": ("coordinate_accuracy_m","location_accuracy_m"),
    "surface_evidence": ("surface_evidence","outcrop_evidence"),
    "image_path": ("image_path",),
}


def normalized(raw):
    result = pd.DataFrame(index=raw.index)
    for field, aliases in ALIASES.items():
        name = next((a for a in aliases if a in raw), None)
        result[field] = raw[name] if name else pd.NA
    result["source_row"] = np.arange(len(raw))
    for field in ("latitude","longitude","li_ppm","coordinate_accuracy_m"):
        result[field] = pd.to_numeric(result[field], errors="coerce")
    return result


def screen(raw, historical, *, source_key):
    """No concentration cutoff chosen by score; high-Li retained as transfer flag."""
    out = normalized(raw)
    base = normalized(historical)
    base = base.loc[base.latitude.between(-90,90) & base.longitude.between(-180,180)]
    if base.empty:
        raise ValueError("Historical geographic domain unavailable")
    valid = out.latitude.between(-90,90) & out.longitude.between(-180,180)
    out["valid_coordinates"] = valid
    out["valid_li"] = np.isfinite(out.li_ppm) & out.li_ppm.ge(0)
    out["nearest_historical_m"] = np.nan
    if valid.any():
        distances, _ = BallTree(np.radians(base[["latitude","longitude"]].to_numpy(float)),
                                metric="haversine").query(
                                    np.radians(out.loc[valid,["latitude","longitude"]].to_numpy(float)), k=1)
        out.loc[valid,"nearest_historical_m"] = distances[:,0]*EARTH_RADIUS_M
    # Broad historical bounding envelope is only a geographic screen, never a geological certification.
    out["within_reference_envelope"] = valid & out.latitude.between(base.latitude.min(),base.latitude.max()) & out.longitude.between(base.longitude.min(),base.longitude.max())
    material = out.material.astype("string").fillna("").str.casefold()
    nonrock = material.str.contains(r"brine|water|salmuera|soil|suelo|sediment|salt|costra|core|drill|mineral separate|glass|travertine", regex=True)
    rock = material.str.contains(r"whole.?rock|outcrop|rock|roca|andesit|basalt|dacite|rhyolit|granite|granodior|ignimbrit|schist|phyllite|gneis|sandstone|tuff|volcanic|intrusive",regex=True) & ~nonrock
    out["material_status"] = np.select([nonrock,rock],["incompatible","rock_candidate"],default="unknown")
    out["method_known"] = out.method.astype("string").fillna("").str.strip().ne("")
    out["publication_known"] = out.publication.astype("string").fillna("").str.strip().ne("")
    out["surface_documented"] = out.surface_evidence.astype("string").fillna("").str.casefold().isin(["true","yes","verified","outcrop"])
    out["accuracy_le_320m"] = out.coordinate_accuracy_m.between(0,320)
    out["near_existing_site"] = out.nearest_historical_m.le(100)
    out["near_historical_5km"] = out.nearest_historical_m.le(5000)
    out["outside_historical_li_range"] = ~out.li_ppm.between(base.li_ppm.min(),base.li_ppm.max())
    out["fixed_positive_21_6"] = out.li_ppm.ge(21.6)
    out["source_key"] = source_key
    out["potential_image_site"] = out.valid_coordinates & out.valid_li & out.within_reference_envelope & rock & ~out.near_existing_site
    out["status"] = np.select(
        [~out.valid_coordinates | ~out.valid_li, nonrock, ~out.within_reference_envelope, out.near_existing_site,
         ~rock, ~out.method_known | ~out.publication_known | ~out.surface_documented | ~out.accuracy_le_320m],
        ["invalid_label_or_coordinates","incompatible_material","geographic_transfer_review","historical_site_overlap_review",
         "material_unresolved","provenance_surface_accuracy_review"], default="candidate_pending_patch_and_geological_review")
    out["admitted"] = False
    return out
