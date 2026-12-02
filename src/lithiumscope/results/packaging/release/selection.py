"""Resolve completed scientific candidates and their recorded dependencies."""
from __future__ import annotations

import json
import re
from pathlib import Path

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.cache_policy import safe_path

RUN = re.compile(r"training_[A-Za-z0-9_]+$")
MODELS = ("model_1", "model_2")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def run_dir(root, model, identity):
    if model not in MODELS or not isinstance(identity, str) or not RUN.fullmatch(identity):
        raise ValueError("Invalid training identity")
    return safe_path(root, f"results/{model}/runs/{identity}")


def record(root, model, identity):
    folder = run_dir(root, model, identity)
    value = read(folder / "run.json")
    if value["run_id"] != identity or value.get("state") != "completed" or value.get("active_process"):
        raise ValueError(f"Not a completed run: {identity}")
    return value


def choose(root, model):
    matches = []
    for path in (root / "results" / model / "runs").glob("*/run.json"):
        value = read(path)
        if value.get("state") != "completed" or value.get("active_process"):
            continue
        summary = value.get("summary", {})
        final = (
            summary.get("academic_domain_comparison", {}).get("complete") is True
            if model == "model_1"
            else summary.get("run_kind") == "final_evaluation"
            and summary.get("final_decision") == "candidate_for_review"
        )
        if final:
            matches.append(value)
    if not matches:
        raise ValueError(f"No completed scientific selection for {model}")
    value = max(matches, key=lambda row: (row.get("completed_at_utc", ""), row["run_id"]))
    identity = value["run_id"]
    folder = safe_path(root, f"models/{model}/trained/{identity}")
    meta = read(folder / "metadata.json")
    if meta.get("run_id") != identity or meta.get("model_group") != model:
        raise ValueError("Model metadata does not match selection")
    if file_sha256(folder / "model.joblib") != meta["model_sha256"]:
        raise ValueError("Selected model hash mismatch")
    if model == "model_1" and not meta.get("academic_target_met"):
        raise ValueError("M1 academic target not achieved")
    return value, meta


def lineage(root, model, final):
    """Follow explicit references; include comparable controls, not all old runs."""
    selected = {}
    pending = [final["run_id"]]
    while pending:
        identity = pending.pop()
        if identity in selected:
            continue
        value = record(root, model, identity)
        selected[identity] = value
        summary = value["summary"]
        for key in ("refinement_source", "reference_run", "refined_run",
                    "rmse_control_run", "weighting_control_run"):
            if summary.get(key):
                pending.append(summary[key])
        path = run_dir(root, model, identity) / "manifests/reduced_training.json"
        if path.is_file():
            reused = read(path).get("reused_from")
            if reused:
                pending.append(reused)
    if model == "model_1":
        # The selected domain comparison is against the prior RMSE control.
        # Intermediate weighting is relevant only if it shares this lineage.
        for path in (root / "results" / model / "runs").glob("*/run.json"):
            value = read(path)
            summary = value.get("summary", {})
            if (value.get("state") == "completed"
                    and summary.get("refinement_source") in selected
                    and value.get("completed_at_utc", "") <= final["completed_at_utc"]
                    and any(key in summary for key in ("rmse_comparison", "weighting_comparison"))):
                selected[value["run_id"]] = value
    return dict(sorted(selected.items()))


def verify_m2_references(root, final):
    path = run_dir(root, "model_2", final["run_id"]) / "manifests/final_evaluation_inputs.json"
    required = {}
    for item in read(path)["references"].values():
        if not isinstance(item, dict) or "files" not in item:
            continue
        folder = run_dir(root, "model_2", item["run_id"])
        for name, digest in item["files"].items():
            rel = (folder.relative_to(root) / name).as_posix()
            source = safe_path(root, rel)
            if file_sha256(source) != digest:
                raise ValueError(f"Frozen input changed: {rel}")
            required[rel] = digest
    if not required:
        raise ValueError("Missing final evaluation reference evidence")
    return required


def select(root):
    models = {}
    for model in MODELS:
        final, meta = choose(root, model)
        models[model] = {"final": final, "metadata": meta, "runs": lineage(root, model, final)}
    required = verify_m2_references(root, models["model_2"]["final"])
    return models, required
