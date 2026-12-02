"""Publish complete, model-owned candidate comparison evidence."""
from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from lithiumscope.results.atomic_exports import write_legacy_evidence_json, write_table
from lithiumscope.results.organization.layout import model_result_root


def _publish_evaluation(results_root, group, evaluation_id, active, candidate, decision, overlap):
    """Publish a complete model-specific result or leave no evaluation directory."""
    results_root = Path(results_root)
    destination = model_result_root(results_root, group, "validation") / "candidates" / evaluation_id
    results_root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".candidate-evaluation-", dir=results_root) as temporary:
        stage = Path(temporary) / "evaluation"
        write_table(stage / "active_predictions.csv", active)
        write_table(stage / "candidate_predictions.csv", candidate)
        write_legacy_evidence_json(stage / "evaluation.json", {
            "schema_version": 2,
            "evaluation_id": evaluation_id,
            "model_group": group,
            "role": "known_demonstration; comparison_only; not independent validation",
            "promotion_allowed": False,
            "overlap_audit": overlap,
            "decision": decision,
        })
        created = []
        parent = destination.parent
        while not parent.exists():
            created.append(parent)
            parent = parent.parent
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            stage.rename(destination)
        except Exception:
            for directory in created:
                if directory.is_dir() and not any(directory.iterdir()):
                    directory.rmdir()
            raise
    return destination / "evaluation.json"
