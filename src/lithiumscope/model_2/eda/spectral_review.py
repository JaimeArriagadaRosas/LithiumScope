"""Descriptive spectral class separation, redundancy, and patch-local QA."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


def feature_review(frame, features, target, folds, eligible):
    x = frame[features].apply(pd.to_numeric, errors="coerce")
    rows, pairs = [], []
    corr = x.corr(method="spearman")
    for i, a in enumerate(features):
        for b in features[i+1:]:
            rho = corr.loc[a, b]
            if np.isfinite(rho) and abs(rho) >= .95:
                pairs.append({"feature_a": a, "feature_b": b, "spearman": float(rho)})
    # Rank separation of each feature only on outer TRAIN, no fitted predictor or TEST selection.
    for i, f in enumerate(folds or [], 1):
        fit = f.train_idx
        keep = np.ones(len(fit), bool) if eligible is None else eligible[fit]
        labels = f.y_train[keep]
        for name in features:
            v = x[name].iloc[fit[keep]].to_numpy(float)
            finite = np.isfinite(v)
            a, y = v[finite], labels[finite]
            both = np.unique(y).size == 2
            auc = roc_auc_score(y, a) if both else np.nan
            rows.append({"fold": i, "feature": name, "block": "v3" if features.index(name)<126 else "rededge",
                         "finite_train": int(finite.sum()), "missing_train": int((~finite).sum()),
                         "positive_median": np.median(a[y==1]) if (y==1).any() else np.nan,
                         "negative_median": np.median(a[y==0]) if (y==0).any() else np.nan,
                         "signed_auc": auc, "separation_auc": max(auc, 1-auc) if both else np.nan})
    return {"spectral_high_correlation": pd.DataFrame(pairs, columns=["feature_a","feature_b","spearman"]),
            "outer_train_feature_separation": pd.DataFrame(rows, columns=["fold","feature","block",
                "finite_train","missing_train","positive_median","negative_median","signed_auc","separation_auc"])}


def quality_review(frame, target):
    cols = [c for c in ("sixband_joint_valid_fraction","rededge_joint_valid_fraction",
        "minimum_band_valid_fraction","center_joint_valid_fraction","sentinel_cloud_cover") if c in frame]
    rows = []
    for name in cols:
        v = pd.to_numeric(frame[name], errors="coerce")
        for cutoff in ([.8,.9,.95,.99,1.] if name != "sentinel_cloud_cover" else [10.,25.,35.]):
            good = v.le(cutoff) if name=="sentinel_cloud_cover" else v.ge(cutoff)
            rows.append({"metric": name, "cutoff": cutoff, "known": int(v.notna().sum()),
                         "meeting": int(good.sum()), "not_meeting": int((v.notna() & ~good).sum()),
                         "unknown": int(v.isna().sum()), "fixed_positive_meeting": int((good & frame[target].ge(21.6)).sum()),
                         "scope": "diagnostic_only_no_test_exclusion"})
    result = frame[[c for c in ("sample_id", "image_sha256", "sentinel_scene_id", "source_cohort",
                                 target, *cols, "train_eligible") if c in frame]].copy()
    if "train_eligible" in result:
        result["review"] = np.where(result.train_eligible, "retain_reference", "inspect_or_reacquire_patch")
    return {"qa_sensitivity": pd.DataFrame(rows, columns=["metric","cutoff","known","meeting","not_meeting",
               "unknown","fixed_positive_meeting","scope"]), "patch_recovery_review": result}


def separation_sensitivity(nearest):
    rows = []
    for fold, part in nearest.groupby("fold"):
        for metres in (100, 640, 1000, 5000, 10000, 25000):
            rows.append({"fold": int(fold), "distance_m": metres, "test_rows": len(part),
                         "test_nearer_than": int(part.nearest_fit_distance_m.lt(metres).sum()),
                         "scope": "descriptive_not_embargo_applied"})
    return pd.DataFrame(rows, columns=["fold","distance_m","test_rows","test_nearer_than","scope"])
