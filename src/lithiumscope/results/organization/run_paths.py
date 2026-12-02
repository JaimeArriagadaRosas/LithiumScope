"""Physical paths for model-owned runs, indexes and figures."""
from pathlib import Path, PurePosixPath


def eda_runs(results, group):
    if group not in {"model_1", "model_2"}:
        raise ValueError("Unknown EDA model")
    return Path(results) / group / "eda" / "runs"


def eda_run(results, group, identity):
    if not isinstance(identity, str) or not identity or Path(identity).name != identity or any(c in identity for c in ("/", "\\", ":")) or identity in {".", ".."}:
        raise ValueError("Invalid EDA run identity")
    path = eda_runs(results, group) / identity
    legacy = path.parent.parent / identity
    if path.exists() and legacy.exists():
        raise ValueError("Ambiguous EDA run location")
    return legacy if legacy.is_dir() else path


def eda_directories(results, group):
    root = eda_runs(results, group)
    names = {p.name for parent in (root, root.parent) for p in parent.glob("eda_*") if p.is_dir()}
    return [eda_run(results, group, name) for name in sorted(names)]


def canonical_eda_reference(relative):
    parts = PurePosixPath(relative).parts
    if len(parts) >= 4 and parts[0] == "results" and parts[1] in {"model_1", "model_2"}:
        if parts[2] == "eda" and parts[3].startswith("eda_"):
            return "/".join((*parts[:3], "runs", *parts[3:]))
        if parts[2] == "eda_index" and parts[1] == "model_2":
            return "/".join((*parts[:2], "eda", "index", *parts[3:]))
    return relative


def expansion_runs(results):
    return Path(results) / "model_1/experiments/expansion/runs"


def expansion_run(results, identity):
    import re
    if not isinstance(identity, str) or not re.fullmatch(r"[0-9]{8}T[0-9]{6}_[0-9a-f]{8}", identity):
        raise ValueError("Invalid expansion run identity")
    new = expansion_runs(results) / identity
    old = new.parent.parent / identity
    if old.exists() and new.exists():
        raise ValueError("Ambiguous expansion run")
    return old if old.is_dir() else new


def figure_relative(relative):
    parts = PurePosixPath(relative).parts
    if len(parts) != 2 or parts[0] != "figures" or not parts[-1].endswith(".png"):
        return relative
    name = parts[-1]
    if name.startswith("eda_"):
        category = "eda"
    elif name.startswith("research_"):
        category = "research"
    elif "_ood_" in name:
        category = "applicability"
    else:
        category = "prediction"
    return "/".join((parts[0], category, name))
