"""Canonical producer paths and logical identities of existing results."""
from pathlib import Path, PurePosixPath

from lithiumscope.core.paths import PROJECT_ROOT, project_relative_path
from lithiumscope.results.organization.relocations import GENERALIZATION_RELOCATIONS, canonical_reference

MODELS = {"model_1", "model_2"}
AREAS = {"eda", "runs", "fine_tuning", "experiments", "validation", "diagnostics", "predictions", "data_preparation"}
SHARED = { "experiments", "tests", "diagnostics", "packaging", "release_candidates"}
MODEL_EXPERIMENTS = {"candidate_audit", "candidate_eda", "expansion", "final_data_closure",
                     "final_data_preparation", "final_treatment_evaluation", "source_catalog"}


def model_result_root(root, model, area):
    if model not in MODELS or area not in AREAS:
        raise ValueError("Unknown model result area")
    return Path(root) / model / area


def experiment_result_root(root, campaign):
    """Resolve a registered experiment identity under its model and responsibility."""
    parts = PurePosixPath(campaign).parts
    if not parts or any(p in {"..", ".", "/"} or chr(92) in p or ":" in p for p in parts):
        raise ValueError("Invalid experiment identity")
    prefix = "results/generalization/" + parts[0]
    destination = GENERALIZATION_RELOCATIONS.get(prefix)
    if destination is None:
        raise ValueError("Unknown experiment identity: " + campaign)
    return Path(root).joinpath(*PurePosixPath(destination).parts[1:], *parts[1:])


def diagnostic_result_root(root, *parts, model=None):
    """Resolve canonical diagnostics relative to the supplied results directory."""
    if any(not part or part in {".", ".."} or "/" in part or "\\" in part or ":" in part for part in parts):
        raise ValueError("Invalid diagnostic path component")
    if model is not None:
        return model_result_root(root, model, "diagnostics").joinpath(*parts)
    return Path(root).joinpath("diagnostics", *parts)


def classify_result(relative):
    """Return logical group, physical group, category and layout disposition."""
    parts = PurePosixPath(relative).parts
    if len(parts) < 3 or parts[0] != "results":
        raise ValueError("Expected result artifact")
    scope = parts[1]
    if scope in MODELS and len(parts) >= 4:
        area = parts[2]
        physical = "/".join(parts[:4]) if len(parts) >= 5 else "/".join(parts[:3])
        if area in AREAS:
            return physical, physical, area, "canonical"
        if area in MODEL_EXPERIMENTS:
            logical = "/".join(("results", scope, "experiments", *PurePosixPath(physical).parts[2:]))
            return logical, physical, "experiments", "historical_contract"
        return physical, physical, area, "review_model_area"
    if scope == "generalization":
        study = parts[2]
        model = next((m for m in sorted(MODELS) if study == m or study.startswith(m + "_")), None)
        physical = "/".join(parts[:4]) if len(parts) >= 5 else "/".join(parts[:3])
        if model:
            logical = "/".join(("results", model, "experiments", "generalization",
                                *PurePosixPath(physical).parts[2:]))
            logical = canonical_reference(physical) if study in {p.rsplit("/", 1)[-1] for p in GENERALIZATION_RELOCATIONS} else logical
            return logical, physical, "experiments", "historical_contract"
        return physical, physical, "experiments", "review_unknown_study"
    if scope == "scientific_simulations":
        study = parts[2]
        physical = "/".join(parts[:3])
        if study.startswith(("m2_", "sentinel_methodology", "leakage_safe_m2")):
            return "results/model_2/experiments/" + study, physical, "experiments", "historical_contract"
        return physical, physical, "experiments", "review_shared_study"
    if scope in SHARED:
        physical = "/".join(parts[:3])
        return physical, physical, scope, "canonical"
    physical = "/".join(parts[:3])
    return physical, physical, scope, "review_unknown_area"


def source_reference(path, *, root=PROJECT_ROOT):
    """Record a relocatable input reference; external inputs are identified by name/hash.

    A basename is descriptive only, never interpreted as an actual workspace path.
    The caller retains the separately computed content digest.
    """
    path = Path(path).resolve()
    try:
        relative = project_relative_path(path, root)
    except ValueError:
        return {"source_path": None, "source_name": path.name, "source_scope": "external"}
    return {"source_path": relative, "source_name": path.name, "source_scope": "workspace"}
