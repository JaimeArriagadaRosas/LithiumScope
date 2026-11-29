"""Compare pending trained candidates without promoting or mixing model outputs."""
from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from uuid import uuid4

from lithiumscope.results.atomic_exports import write_legacy_evidence_json, write_table
from lithiumscope.results.organization.layout import MODELS, model_result_root

if TYPE_CHECKING:
    from lithiumscope.evaluation.candidates.evaluator import CandidateEvaluationResult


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


def _compare_m1(cases, active_bundle, candidate_bundle):
    from lithiumscope.evaluation.candidates import evaluator as ev
    from lithiumscope.evaluation.candidates.gates import comparable_cases

    active, _ = ev.predict_model_1_frame(cases, bundle=active_bundle)
    candidate, _ = ev.predict_model_1_frame(cases, bundle=candidate_bundle)
    active_metrics = ev.model_1_external_metrics(active)
    candidate_metrics = ev.model_1_external_metrics(candidate)
    passed, reasons = ev.model_1_gate(active_metrics, candidate_metrics)
    if not comparable_cases(active, candidate, cases, prediction_column="Li_icpms_predicted"):
        passed = False
        reasons.append("non_comparable_case_coverage")
    return active, candidate, active_metrics, candidate_metrics, passed, reasons


def _compare_m2(cases, active_bundle, candidate_bundle):
    from lithiumscope.evaluation.candidates import evaluator as ev
    from lithiumscope.evaluation.candidates.gates import comparable_cases

    demo_cfg = ev.load_config("prediction")["demonstration"]
    imagery = ev.prepare_case_images(
        cases, ev.demonstration_imagery_cache(),
        datetime_override=str(demo_cfg["sentinel_datetime"]),
    )
    active, _ = ev.score_model_2_cases(
        imagery, bundle=active_bundle, strict=True, include_abstentions=True)
    candidate, _ = ev.score_model_2_cases(
        imagery, bundle=candidate_bundle, strict=True, include_abstentions=True)
    active_reference = float(active_bundle["threshold_ppm"])
    candidate_reference = float(candidate_bundle["threshold_ppm"])
    active_metrics = ev.model_2_external_metrics(
        active, threshold_ppm=active_reference,
        probability_threshold=float(active_bundle.get("operating_threshold", 0.5)))
    candidate_metrics = ev.model_2_external_metrics(
        candidate, threshold_ppm=candidate_reference,
        probability_threshold=float(candidate_bundle.get("operating_threshold", 0.5)))
    passed, reasons = ev.model_2_gate(
        active_metrics, candidate_metrics,
        same_reference_threshold=abs(active_reference - candidate_reference) <= 1e-12)
    if not comparable_cases(active, candidate, cases, prediction_column="prospectivity_score"):
        passed = False
        reasons.append("non_comparable_case_coverage")
    return active, candidate, active_metrics, candidate_metrics, passed, reasons


def evaluate_pending_candidates(
    *, promote_if_better: bool = False, model_group: str | None = None,
) -> CandidateEvaluationResult:
    if promote_if_better:
        raise ValueError("Promotion requires an independent holdout; demonstration is comparison only.")
    if model_group is not None and model_group not in MODELS:
        raise ValueError("Unknown model group")
    from lithiumscope.evaluation.candidates import evaluator as ev
    from lithiumscope.persistence.model_deserialization import load_model_artifact

    groups = (model_group,) if model_group else ("model_1", "model_2")
    targets = {group: paths for group, paths in ev._evaluation_targets().items() if group in groups}
    evaluation_id = f"candidate_evaluation_{ev._timestamp_with_offset()}_{uuid4().hex[:12]}"
    decisions = {}
    manifests = {}
    for group in groups:
        if group not in targets:
            decisions[group] = {"status": "not_evaluated", "reason": "falta modelo activo o candidato pendiente"}
    if targets:
        cases = ev.ensure_case_ids(ev.load_demonstration_cases())
        overlap = ev.audit_demo_overlap(cases)
        for group in groups:
            if group not in targets:
                continue
            active_path, candidate_path = targets[group]
            active_bundle = load_model_artifact(active_path, model_group=group)
            candidate_bundle = load_model_artifact(candidate_path, model_group=group)
            compare = _compare_m1 if group == "model_1" else _compare_m2
            active, candidate, active_metrics, candidate_metrics, passed, reasons = compare(
                cases, active_bundle, candidate_bundle)
            decision = ev._record_decision(
                model_group=group, active_path=active_path, candidate_path=candidate_path,
                active_metrics=active_metrics, candidate_metrics=candidate_metrics,
                passed=passed, reasons=reasons, evaluation_id=evaluation_id,
                promote_if_better=False)
            manifests[group] = _publish_evaluation(
                ev.RESULTS_DIR, group, evaluation_id, active, candidate, decision, overlap)
            decisions[group] = decision
    return ev.CandidateEvaluationResult(
        evaluation_id=evaluation_id, manifest_paths=manifests, decisions=decisions)
