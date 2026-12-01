"""Conservative site screening: chemistry, material, provenance, domain and imagery."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree
from lithiumscope.core.scientific.spatial_audit import EARTH_RADIUS_M

ALIASES = {
    "sample_id": ("sample_id","source_sample","Sample","sample","Event"),
    "li_ppm": ("Li_icpms","li_ppm","Li_ppm","Li [µg/g]","Li(PPM)"),
    "latitude": ("latitude","Latitude","Latitude (Y)"),
    "longitude": ("longitude","Longitude","Longitude (X)","Logintude (X)"),
    "material": ("material","Material","MATERIAL","rock_type","Rock_type","Rock Type","ROCK TYPE","lithology","Comment"),
    "li_flag": ("li_flag","Li_flag","source_li_censoring"),
    "geological_domain_evidence": ("geological_domain_evidence",),
    "source_dataset": ("source_dataset","source"),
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
        result[field] = pd.to_numeric(result[field], errors="coerce").astype(float)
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
    flag = out.li_flag.astype("string").fillna("").str.strip().str.casefold()
    out["li_censoring_review"] = ~flag.isin(["","none","exact","not_censored","nan","ok"])
    out["valid_li"] = np.isfinite(out.li_ppm) & out.li_ppm.ge(0) & ~out.li_censoring_review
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
    out["material_status"] = np.select([nonrock.to_numpy(bool),rock.to_numpy(bool)],["incompatible","rock_candidate"],default="unknown")
    def known(field):
        return ~out[field].astype("string").fillna("").str.strip().str.casefold().isin(
            ["","unknown","not_verified","nan","none","n/a","<na>"])
    out["method_known"] = known("method")
    out["publication_known"] = known("publication")
    out["geological_domain_documented"] = known("geological_domain_evidence")
    out["partial_digest_review"] = out.method.astype("string").fillna("").str.casefold().str.contains(
        r"aqua.regia|partial|parcial|leach|washed", regex=True)
    out["surface_documented"] = out.surface_evidence.astype("string").fillna("").str.casefold().isin(["true","yes","verified","outcrop"])
    out["accuracy_le_320m"] = out.coordinate_accuracy_m.between(0,320)
    out["near_existing_site"] = out.nearest_historical_m.le(100)
    out["near_historical_5km"] = out.nearest_historical_m.le(5000)
    out["outside_historical_li_range"] = ~out.li_ppm.between(base.li_ppm.min(),base.li_ppm.max())
    out["fixed_positive_21_6"] = out.li_ppm.ge(21.6)
    out["source_key"] = source_key
    out["potential_image_site"] = out.valid_coordinates & out.valid_li & out.within_reference_envelope & rock & ~out.near_existing_site
    conditions = [~out.valid_coordinates | ~out.valid_li, nonrock, ~out.within_reference_envelope,
                  out.near_existing_site, ~rock, out.partial_digest_review,
                  ~out.method_known | ~out.publication_known | ~out.surface_documented | ~out.accuracy_le_320m,
                  ~out.geological_domain_documented]
    out["status"] = np.select([c.to_numpy(dtype=bool,na_value=False) for c in conditions],
        ["invalid_label_or_coordinates","incompatible_material","geographic_transfer_review","historical_site_overlap_review",
         "material_unresolved","analytical_transfer_review","provenance_surface_accuracy_review",
         "geological_domain_review"], default="candidate_pending_patch_and_independence_review")
    out["admitted"] = False
    return out
