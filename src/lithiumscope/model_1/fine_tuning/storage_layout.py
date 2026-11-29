"""Canonical directories for fine-tuning evidence; no scientific execution."""
from pathlib import Path

LAYOUT_VERSION = 2
BASE = Path("results/model_1/fine_tuning")
AREAS = {"preflight": "preflights", "diagnosis": "diagnostics",
         "parameters": "parameters", "spatial": "runs/spatial",
         "academic": "runs/academic", "summary": "summaries"}


def area(base, kind):
    return Path(base) / AREAS[kind]


def artifact(base, kind, name):
    if (not isinstance(name, str) or not name.startswith(kind + "_")
            or Path(name).name != name or "/" in name or chr(92) in name):
        raise ValueError("Invalid refinement artifact identity")
    return area(base, kind) / name


def require_migrated(base):
    base = Path(base)
    if base.exists() and any(item.name.startswith(tuple(k + "_" for k in AREAS))
                             for item in base.iterdir()):
        raise ValueError("Unmigrated refinement evidence; run approved migration before execution")


def verified_digest(inputs, relative, canonical_reference):
    """Resolve a logical sealed key without rewriting the historical manifest."""
    matches = [digest for key, digest in inputs.items()
               if canonical_reference(key) == canonical_reference(relative)]
    if not matches or len(set(matches)) != 1:
        raise ValueError("Missing or ambiguous sealed evidence digest")
    return matches[0]
