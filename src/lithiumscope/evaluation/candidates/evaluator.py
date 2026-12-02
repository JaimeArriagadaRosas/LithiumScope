"""Compare pending models without promoting candidates or mixing evidence."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path

from uuid import uuid4

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.model_1.prediction.predictor import (
    predict_model_1_frame,
)
from lithiumscope.persistence.active_models import (
    active_model_path,
)
from lithiumscope.persistence.candidates import (
    latest_pending_candidate,
)
from lithiumscope.prediction.inputs.case_identity import ensure_case_ids
from lithiumscope.prediction.analysis.metrics import model_1_external_metrics, model_2_external_metrics
from lithiumscope.evaluation.candidates.gates import (
    model_1_gate,
    model_2_gate, comparable_cases,
)
from lithiumscope.prediction.execution.model_2_scoring import _score_model_2_cases as score_model_2_cases
from lithiumscope.prediction.demonstration.cases import (
    audit_demo_overlap,
    demonstration_imagery_cache,
    load_demonstration_cases,
)
from lithiumscope.evaluation.candidates.publication import _publish_evaluation
from lithiumscope.results.organization.layout import MODELS
from lithiumscope.prediction.inputs.imagery import (
    prepare_case_images,
)


@dataclass(frozen=True)
class CandidateEvaluationResult:
    evaluation_id: str
    manifest_paths: dict[str, Path]
    decisions: dict[str, dict]


def _timestamp_with_offset() -> str:
    now = datetime.now().astimezone()
    offset = now.strftime("%z")
    sign = (
        "p"
        if offset.startswith("+")
        else "m"
    )
    digits = (
        offset[1:]
        if offset
        else "0000"
    )
    return (
        now.strftime("%Y%m%d_%H%M%S")
        + f"_{sign}{digits}"
    )


def _metadata(
    model_path: Path,
) -> dict:
    path = (
        model_path.parent
        / "metadata.json"
    )
    if not path.is_file():
        return {}
    try:
        payload = json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )
    except (
        OSError,
        json.JSONDecodeError,
    ):
        return {}
    return (
        payload
        if isinstance(payload, dict)
        else {}
    )


def _identity(
    model_path: Path,
) -> dict:
    metadata = _metadata(
        model_path
    )
    return {
        "run_id": metadata.get(
            "run_id",
            model_path.parent.name,
        ),
        "algorithm": metadata.get(
            "algorithm",
            "unknown",
        ),
        "variant_id": metadata.get(
            "variant_id"
        ),
        "target_transform": metadata.get(
            "target_transform",
            "identity",
        ),
        "feature_extractor_version": metadata.get(
            "feature_extractor_version"
        ),
        "model_path": str(model_path),
        "model_sha256": file_sha256(
            model_path
        ),
    }


def _evaluation_targets() -> dict[str, tuple[Path, Path]]:
    targets: dict[str, tuple[Path, Path]] = {}
    for model_group in (
        "model_1",
        "model_2",
    ):
        active = active_model_path(
            model_group
        )
        candidate = latest_pending_candidate(
            model_group
        )
        if (
            active is not None
            and candidate is not None
        ):
            targets[model_group] = (
                active,
                candidate,
            )
    return targets


def _record_decision(
    *,
    model_group: str,
    active_path: Path,
    candidate_path: Path,
    active_metrics: dict,
    candidate_metrics: dict,
    passed: bool,
    reasons: list[str],
    evaluation_id: str,
    promote_if_better: bool,
) -> dict:
    # The known demonstration set is not independent validation.
    # Preserve the pending candidate and the active model, regardless of metrics.
    return {
        "status": "comparison_only",
        "passed_gate": False,
        "demo_metrics_passed": bool(passed),
        "promoted": False,
        "promotion_requested": bool(promote_if_better),
        "reasons": [*reasons, "independent_holdout_required"],
        "evaluation_id": evaluation_id,
        "model_group": model_group,
        "active": _identity(active_path),
        "candidate": _identity(candidate_path),
        "active_external_metrics": active_metrics,
        "candidate_external_metrics": candidate_metrics,
    }


def _compare_m1(cases, active_bundle, candidate_bundle):

    active, _ = predict_model_1_frame(cases, bundle=active_bundle)
    candidate, _ = predict_model_1_frame(cases, bundle=candidate_bundle)
    active_metrics = model_1_external_metrics(active)
    candidate_metrics = model_1_external_metrics(candidate)
    passed, reasons = model_1_gate(active_metrics, candidate_metrics)
    if not comparable_cases(active, candidate, cases, prediction_column="Li_icpms_predicted"):
        passed = False
        reasons.append("non_comparable_case_coverage")
    return active, candidate, active_metrics, candidate_metrics, passed, reasons


def _compare_m2(cases, active_bundle, candidate_bundle):

    demo_cfg = load_config("prediction")["demonstration"]
    imagery = prepare_case_images(
        cases, demonstration_imagery_cache(),
        datetime_override=str(demo_cfg["sentinel_datetime"]),
    )
    active, _ = score_model_2_cases(
        imagery, bundle=active_bundle, strict=True, include_abstentions=True)
    candidate, _ = score_model_2_cases(
        imagery, bundle=candidate_bundle, strict=True, include_abstentions=True)
    active_reference = float(active_bundle["threshold_ppm"])
    candidate_reference = float(candidate_bundle["threshold_ppm"])
    active_metrics = model_2_external_metrics(
        active, threshold_ppm=active_reference,
        probability_threshold=float(active_bundle.get("operating_threshold", 0.5)))
    candidate_metrics = model_2_external_metrics(
        candidate, threshold_ppm=candidate_reference,
        probability_threshold=float(candidate_bundle.get("operating_threshold", 0.5)))
    passed, reasons = model_2_gate(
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
    from lithiumscope.persistence.model_deserialization import load_model_artifact

    groups = (model_group,) if model_group else ("model_1", "model_2")
    targets = {group: paths for group, paths in _evaluation_targets().items() if group in groups}
    evaluation_id = f"candidate_evaluation_{_timestamp_with_offset()}_{uuid4().hex[:12]}"
    decisions = {}
    manifests = {}
    for group in groups:
        if group not in targets:
            decisions[group] = {"status": "not_evaluated", "reason": "falta modelo activo o candidato pendiente"}
    if targets:
        cases = ensure_case_ids(load_demonstration_cases())
        overlap = audit_demo_overlap(cases)
        for group in groups:
            if group not in targets:
                continue
            active_path, candidate_path = targets[group]
            active_bundle = load_model_artifact(active_path, model_group=group)
            candidate_bundle = load_model_artifact(candidate_path, model_group=group)
            compare = _compare_m1 if group == "model_1" else _compare_m2
            active, candidate, active_metrics, candidate_metrics, passed, reasons = compare(
                cases, active_bundle, candidate_bundle)
            decision = _record_decision(
                model_group=group, active_path=active_path, candidate_path=candidate_path,
                active_metrics=active_metrics, candidate_metrics=candidate_metrics,
                passed=passed, reasons=reasons, evaluation_id=evaluation_id,
                promote_if_better=False)
            manifests[group] = _publish_evaluation(
                RESULTS_DIR, group, evaluation_id, active, candidate, decision, overlap)
            decisions[group] = decision
    return CandidateEvaluationResult(
        evaluation_id=evaluation_id, manifest_paths=manifests, decisions=decisions)
