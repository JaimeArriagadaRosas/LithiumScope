"""Semantic physical storage for model-owned figures."""
from pathlib import PurePosixPath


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
