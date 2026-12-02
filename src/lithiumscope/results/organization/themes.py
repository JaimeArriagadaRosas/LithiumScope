"""Stable, explicit families for scientific presentation (not training storage)."""
from pathlib import Path
import re

EDA_TECHNICAL = frozenset({
    "cohort_summary", "outer_train_summary", "outer_train_features",
    "feature_profiles", "censoring", "coordinate_alias_audit", "identity_review",
    "outer_spatial_nearest", "outer_spatial_summary", "qc_recovery_review",
    "stage_column_missingness", "stage_exclusions", "stage_sources", "patch_quality",
})
VARIANTS = (
    "fold_metrics", "oof_predictions", "robustness", "high_lithium_confusion",
    "high_lithium_residuals", "reliability", "inner_operating",
)


def theme(name, scope):
    key = Path(name).stem.casefold()
    if scope == "eda":
        if key.startswith(("outer_", "spatial_", "coordinate_", "sample_identity", "identity_", "possible_identity")):
            return "spatial_analysis"
        if key.startswith(("qc_", "stage_", "missingness", "censoring", "exclusion", "preparation", "patch_", "qa_", "scene_", "sample_provenance", "target_analytical")):
            return "data_quality"
        return "dataset_analysis"
    if scope == "preparation":
        if key.startswith(("source_", "acquisition", "historical_recovery", "ndre_", "scene_", "patch_")):
            return "acquisition_review"
        if key.startswith(("outer_", "spatial_", "fold_", "site_")):
            return "spatial_validation"
        if "treatment" in key or "weight" in key:
            return "treatment_evaluation"
        return "data_quality"
    if key.startswith(("pipeline", "stage_", "source_", "dataset_", "coordinate_", "model_1_feature", "prepared_sample", "preprocessing")):
        return "data_processing"
    if key in {"correlations"}:
        return "data_processing"
    if key.startswith(("oof_", "predictions", "baseline_oof", "geographic_baseline_oof", "reduced_spatial_oof", "winner_operating_development_oof", "final_evaluation_inner_oof")):
        return "predictions"
    if key.startswith(("competition", "ranking", "fold_metrics", "folds", "final_parameters", "final_training_selection", "baseline_fold", "geographic_baseline_fold", "optuna_", "optimization", "parameter", "final_evaluation_folds")):
        return "competition"
    return "scientific_diagnostics"


def variant_family(stem):
    for prefix in VARIANTS:
        match = re.fullmatch(re.escape(prefix) + r"_(.+)", stem)
        if match:
            return prefix, match.group(1)
    return None


def eda_presentation_only(path):
    return Path(path).stem not in EDA_TECHNICAL
