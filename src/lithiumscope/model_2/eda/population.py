"""M2 concentration, label, identity and spatial representativeness diagnostics."""
from __future__ import annotations

import numpy as np
import pandas as pd


def target_profiles(frame, target, group):
    values = pd.to_numeric(frame[target], errors="coerce")
    valid = values.notna() & np.isfinite(values) & values.ge(0)
    bands = pd.cut(values, [-np.inf, 0, 10, 20, 21.6, 40, 60, 100, np.inf])
    detail = frame.assign(li_ppm=values, valid_li=valid, li_band=bands.astype(str),
                          high_fixed_21_6=values.ge(21.6))
    lat = next((c for c in ("latitude", "Latitude") if c in frame), None)
    if lat:
        detail["latitude_band"] = pd.cut(pd.to_numeric(frame[lat], errors="coerce"),
                                        [-90, -40, -30, -20, -10, 0, 10, 90]).astype(str)
    axes = [c for c in ("source_dataset", "source_cohort", "latitude_band", group,
                        "sentinel_scene_id", "rock_type", "publication", "material") if c in detail]
    records = []
    for axis in [None, *axes]:
        parts = [("all", detail)] if axis is None else detail.groupby(axis, dropna=False, observed=True)
        for key, part in parts:
            v = part.loc[part.valid_li, "li_ppm"]
            records.append({"axis": axis or "all", "stratum": str(key), "rows": len(part),
                            "valid_li": len(v), "zeros": int(v.eq(0).sum()),
                            "min_ppm": v.min(), "q025_ppm": v.quantile(.025),
                            "q25_ppm": v.quantile(.25), "median_ppm": v.median(),
                            "q75_ppm": v.quantile(.75), "q975_ppm": v.quantile(.975),
                            "max_ppm": v.max(), "positive_fixed_21_6": int(v.ge(21.6).sum()),
                            "qa_eligible": int(part.train_eligible.sum()) if "train_eligible" in part else None})
    sensitivity = []
    for threshold in sorted({10., 15., 20., 21.6, 25., 30., 40., *[float(values[valid].quantile(q)) for q in (.65,.75,.85)]}):
        positive = valid & values.ge(threshold)
        sensitivity.append({"threshold_ppm": threshold, "positive": int(positive.sum()),
                            "negative": int((valid & ~positive).sum()),
                            "positive_groups": frame.loc[positive, group].nunique(),
                            "negative_groups": frame.loc[valid & ~positive, group].nunique(),
                            "scope": "descriptive_not_label_selection"})
    return {"target_strata": pd.DataFrame(records),
            "target_bands": detail.groupby(["li_band"], dropna=False).size().rename("rows").reset_index(),
            "label_sensitivity": pd.DataFrame(sensitivity)}


def identity_profiles(frame, features, target, group, folds):
    # Exact identical input values are distinct from identical raster files or sites.
    data = frame[features].apply(pd.to_numeric, errors="coerce").astype(float)
    data = data.mask(data.eq(0), 0.)
    signatures = pd.util.hash_pandas_object(data, index=False).map(lambda v: format(int(v), "016x"))
    work = pd.DataFrame({"position": np.arange(len(frame)), "li_ppm": frame[target],
                         "feature_signature": signatures, "spatial_group": frame[group]})
    for name in ("sample_id", "image_sha256", "sentinel_scene_id", "source_dataset", "latitude", "longitude"):
        if name in frame:
            work[name] = frame[name].to_numpy()
    lat = next((c for c in ("latitude", "Latitude") if c in frame), None)
    lon = next((c for c in ("longitude", "Longitude") if c in frame), None)
    if lat and lon:
        coords = frame[[lat, lon]].apply(pd.to_numeric, errors="coerce")
        work["site_exact"] = coords.apply(lambda row: f"{row.iloc[0]:.8f},{row.iloc[1]:.8f}"
                                          if np.isfinite(row).all() else None, axis=1)
    work["fold"] = 0
    work["fold_label"] = np.nan
    if folds is not None:
        for i, f in enumerate(folds, 1):
            work.loc[f.test_idx, "fold"] = i
            work.loc[f.test_idx, "fold_label"] = f.y_test
    work["fixed_label"] = work.li_ppm.ge(21.6).astype(int)
    rows = []
    for axis in ("feature_signature", "image_sha256", "site_exact"):
        if axis not in work:
            continue
        for key, part in work.dropna(subset=[axis]).groupby(axis):
            if len(part) < 2 or str(key).strip() == "":
                continue
            counts = part.fixed_label.value_counts()
            rows.append({"identity_type": axis, "identity": str(key), "rows": len(part),
                         "li_min": part.li_ppm.min(), "li_max": part.li_ppm.max(),
                         "fixed_positive": int(part.fixed_label.sum()),
                         "fixed_conflicting": len(counts) > 1,
                         "fixed_minority": int(counts.min()) if len(counts) > 1 else 0,
                         "fold_label_conflict": part.fold_label.dropna().nunique() > 1,
                         "groups": part.spatial_group.nunique(), "outer_test_folds": part.fold.nunique(),
                         "sample_positions": ";".join(map(str, part.position))})
    return {"sample_identity": work, "identity_conflicts": pd.DataFrame(rows, columns=[
        "identity_type","identity","rows","li_min","li_max","fixed_positive","fixed_conflicting",
        "fixed_minority","fold_label_conflict","groups","outer_test_folds","sample_positions"])}


def fold_label_support(frame, folds, target, group, eligible):
    rows = []
    if folds is not None:
        for i, f in enumerate(folds, 1):
            mask = np.ones(len(f.train_idx), bool) if eligible is None else eligible[f.train_idx]
            fit = f.train_idx[mask]
            fit_labels = f.y_train[mask]
            for label in (0, 1):
                train = fit[fit_labels == label]
                test = f.test_idx[f.y_test == label]
                rows.append({"fold": i, "class": label, "threshold_ppm": f.label_threshold_ppm,
                             "fit_rows": len(train), "test_rows": len(test),
                             "fit_groups": frame.iloc[train][group].nunique(),
                             "test_groups": frame.iloc[test][group].nunique(),
                             "fit_li_min": frame.iloc[train][target].min(),
                             "fit_li_max": frame.iloc[train][target].max(),
                             "test_li_min": frame.iloc[test][target].min(),
                             "test_li_max": frame.iloc[test][target].max(),
                             "fit_class_available": bool(len(train))})
    return pd.DataFrame(rows, columns=["fold","class","threshold_ppm","fit_rows","test_rows",
        "fit_groups","test_groups","fit_li_min","fit_li_max","test_li_min","test_li_max","fit_class_available"])
