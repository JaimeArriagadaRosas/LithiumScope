from __future__ import annotations
from lithiumscope.runtime.progress_events import progress_stage

import json
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.model_2.prediction.spectral_contract import prepare_spectral_input, SpectralAbstention
from lithiumscope.model_2.schema import out_of_range_fraction
from lithiumscope.core.scientific.evaluation.applicability import complete_range_profile
from lithiumscope.persistence.load_model import load_latest_model


def score_model_2_image(
    path: Path,
    *,
    bundle: dict | None = None,
    allow_acquisition: bool = True,
    spectral_cache: Path | None = None,
) -> tuple[dict, dict]:
    if bundle is None:
        bundle, _ = load_latest_model("model_2")

    required_coverage = bundle.get("quality_min_joint_valid")
    try:
        frame, spectral = prepare_spectral_input(path, bundle, **({} if allow_acquisition else {"allow_acquisition": False}),
            **({} if spectral_cache is None else {"spectral_cache":spectral_cache}))
    except SpectralAbstention as exc:
        warning = "INSUFFICIENT_SPECTRAL_COVERAGE" if exc.status == "ABSTAIN_LOW_SPECTRAL_COVERAGE" else "INSUFFICIENT_SPECTRAL_EVIDENCE"
        return ({
            "image": str(path), "prospectivity_score": None, "priority": "abstencion",
            "operating_positive": None, "operating_threshold": bundle.get("operating_threshold", .5),
            "algorithm": bundle.get("algorithm", "unknown"), "applicability_warning": warning,
            "quality_status": exc.status, "warning": str(exc), **exc.details,
        }, {"quality_status": exc.status, "warning": str(exc), **exc.details})
    expected = list(bundle["features"])
    valid_coverage = spectral["joint_valid_fraction"]
    missing = []
    fusion=bundle.get("geographic_fusion")
    components={}
    if fusion is not None:
        from lithiumscope.model_2.final_evaluation.geography import append_coordinates
        from lithiumscope.model_2.final_evaluation.fusion import SpectralGeographicEstimator
        if (not isinstance(bundle["estimator"],SpectralGeographicEstimator)
                or fusion.get("coordinate_columns")!=["latitude","longitude"]
                or float(fusion["weight"])!=bundle["estimator"].weight):
            raise ValueError("Geographic fusion metadata and estimator differ")
        coords=spectral.get("prediction_coordinates")
        if not coords:
            raise ValueError("Hybrid prediction requires verified patch coordinates")
        hybrid=append_coordinates(frame[expected],pd.DataFrame([coords]))
        combined,sp,geo,dist=bundle["estimator"].predict_components(hybrid)
        score=float(combined[0])
        components={"spectral_score":float(sp[0]),"geographic_score":float(geo[0]),
            "geographic_weight":float(bundle["estimator"].weight),"nearest_train_m":float(dist[0]),
            "variant_id":bundle.get("variant_id"),
            "geographic_applicability_warning":("DISTANT_GEOGRAPHIC_REFERENCE" if dist[0]>fusion.get("inner_nearest_distance_q95_m",float("inf")) else "OK")}
    else:
        score = float(bundle["estimator"].predict_proba(frame[expected])[0, 1])
    if not np.isfinite(score) or not 0 <= score <= 1:
        raise ValueError("Estimator emitted an invalid prospectivity score")
    operating_threshold = float(
        bundle.get("operating_threshold", 0.5)
    )
    if not np.isfinite(operating_threshold) or not 0<=operating_threshold<=1:
        raise ValueError("Invalid operating score threshold")
    operating_positive = score >= operating_threshold
    label = "alta" if score >= 0.70 else "media" if score >= 0.40 else "baja"
    profile = bundle.get("applicability_profile", {})
    profile_complete = complete_range_profile(profile, expected)
    applicability = out_of_range_fraction(frame, profile) if profile_complete else float("nan")

    payload = {
        "image": str(path),
        "prospectivity_score": score,
        "priority": label,
        "operating_positive": bool(operating_positive),
        "operating_threshold": operating_threshold,
        "algorithm": bundle.get("algorithm", "unknown"),
        "out_of_training_range_fraction": applicability,
        "applicability_warning": ("OUT_OF_DOMAIN" if applicability > .25 else "OK") if profile_complete else "INSUFFICIENT_PROFILE",
        "warning": "Prioritization score, not deposit probability.",
        **components,
    }
    if required_coverage is not None:
        payload["quality_status"] = "EVALUATED"
        payload["joint_valid_fraction"] = valid_coverage
    diagnostics = {
        "expected_features": expected,
        **components,
        "missing_features": missing,
        "profile_complete": profile_complete,
        **spectral,
        "out_of_training_range_fraction": float(applicability),
        "threshold_ppm": bundle.get("threshold_ppm"),
        "target_quantile": bundle.get("target_quantile"),
        "operating_threshold": operating_threshold,
        "operating_threshold_objective": bundle.get(
            "operating_threshold_objective"
        ),
    }
    if required_coverage is not None:
        diagnostics["quality_status"] = "EVALUATED"
        diagnostics["joint_valid_fraction"] = valid_coverage
        diagnostics["required_joint_valid_fraction"] = float(required_coverage)
    return payload, diagnostics


def predict_model_2(
    path: Path,
    *,
    destination_dir: Path | None = None,
) -> tuple[dict, Path, Path]:
    with progress_stage('Carga del modelo', 'Modelo 2') as stage:
        bundle, model_path = load_latest_model("model_2")
        stage.finish(model_path.parent.name)

    with progress_stage('Predicción espacial M2', 'Extracción espectral e inferencia') as stage:
        payload, diagnostics = score_model_2_image(path, bundle=bundle)
        stage.finish("Score calculado" if payload["prospectivity_score"] is not None else "Abstención", warning=payload["prospectivity_score"] is None)

    with progress_stage("Publicación local", "Predicciones y diagnósticos"):
        diagnostics.update(
            {
                "input_path": str(path),
                "input_sha256": file_sha256(path),
                "model_path": str(model_path),
                "model_sha256": file_sha256(model_path),
            }
        )
        if destination_dir is None:
            from lithiumscope.results.prediction_storage import publish_individual
            destination = publish_individual(RESULTS_DIR, "model_2", pd.DataFrame([payload]), diagnostics, path, model_path)
            return payload, destination, model_path

        destination = (
            destination_dir
            / f"{path.stem}_prospectivity.csv"
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame([payload]).to_csv(destination, index=False)

        destination.with_name(destination.stem + "_diagnostics.json").write_text(
            json.dumps(diagnostics, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        return payload, destination, model_path
