"""Canonical physical files and logical configuration groups (stdlib only)."""

CONFIG_SECTIONS = {
    "app.yaml": ("app", "paths", "reproducibility"),
    "distribution.yaml": ("github",),
    "logging.yaml": ("logging",),
    "resources.yaml": ("resources",),
    "prediction.yaml": ("interpretation",),
    "demonstration.yaml": ("demonstration",),
    "models/model_1/data.yaml": ("data_sources", "data"),
    "models/model_1/training.yaml": ("model", "validation", "optimization", "competition", "baseline", "robustness", "reduced_training"),
    "models/model_1/fine_tuning.yaml": ("spatial", "search_spaces", "objective", "pruning", "academic", "treatments", "extrapolation", "robustness", "references", "candidate"),
    "models/model_2/data.yaml": ("training", "quality_training"),
    "models/model_2/imagery.yaml": ("imagery",),
    "models/model_2/fine_tuning.yaml": ("reference", "refinement", "final_evaluation"),
    "models/model_2/training.yaml": ("model", "validation", "optimization", "decision_threshold", "competition", "release_gate", "baseline", "prospective_evaluation"),
}

CONFIG_GROUPS = {
    "app": ("app.yaml",),
    "distribution": ("distribution.yaml",),
    "logging": ("logging.yaml",),
    "resources": ("resources.yaml",),
    "prediction": ("prediction.yaml",),
    "demonstration": ("demonstration.yaml",),
    "model_1": ("models/model_1/data.yaml", "models/model_1/training.yaml"),
    "model_1_fine_tuning": ("models/model_1/fine_tuning.yaml",),
    "model_2": ("models/model_2/data.yaml", "models/model_2/imagery.yaml", "models/model_2/training.yaml"),
    "model_2_fine_tuning": ("models/model_2/fine_tuning.yaml",),
}

# Frozen M2 scientific input remains at its original path until hito C.
FROZEN_PARTITIONS = "model_2_frozen_spatial_folds_706.json"
DEFAULT_CONFIG_FILES = (*CONFIG_SECTIONS, FROZEN_PARTITIONS)
