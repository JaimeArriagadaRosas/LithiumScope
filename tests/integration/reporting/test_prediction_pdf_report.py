from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from reportlab.platypus import PageBreak

from lithiumscope.prediction.analysis.interpretation import (
    integrated_case_text,
    model_1_case_text,
    model_2_case_text,
)
from lithiumscope.reporting.service import write_pdf_report
from lithiumscope.reporting.figures.satellite import (
    _satellite_preview_grid_shape,
    save_satellite_input_preview,
)
from lithiumscope.reporting.rendering.formatting import (
    nonnegative_interval,
    operating_classification,
)
from lithiumscope.core.scientific.report_context import (
    _out_of_domain_count,
)
from lithiumscope.reporting.sections.spatial import (
    build_spatial,
)
from lithiumscope.reporting.rendering.styles import build_styles


def test_pdf_report_is_generated_with_case_sections(tmp_path: Path):
    m1 = pd.DataFrame(
        [
            {
                "case_id": "case_a",
                "Li_icpms": 25.0,
                "Li_icpms_predicted": 8.0,
                "Li_icpms_interval_low_q90": -6.94,
                "Li_icpms_interval_high_q90": 22.03,
                "out_of_training_range_fraction": 0.1,
                "applicability_warning": "OK",
                "scientific_interpretation": "Interpretacion M1.",
            }
        ]
    )
    m2 = pd.DataFrame(
        [
            {
                "case_id": "case_a",
                "Li_icpms": 25.0,
                "prospectivity_score": 0.175,
                "priority": "baja",
                "operating_positive": True,
                "operating_threshold": 0.088,
                "out_of_training_range_fraction": 0.3,
                "applicability_warning": "OUT_OF_DOMAIN",
                "sentinel_scene_id": "scene_a",
                "sentinel_cloud_cover": 3.5,
                "sentinel_datetime": "2025-01-01T10:00:00Z",
                "scientific_interpretation": "Interpretacion M2.",
            }
        ]
    )
    paired = m1[["case_id", "Li_icpms", "Li_icpms_predicted"]].merge(
        m2[["case_id", "prospectivity_score", "priority"]],
        on="case_id",
    )
    concordance = paired.copy()
    concordance["concordance"] = "divergente_m2_alto"
    concordance["scientific_interpretation"] = "Lectura integrada."

    destination = write_pdf_report(
        tmp_path / "report.pdf",
        title="LithiumScope - Demo",
        run_id="demonstration_test",
        mode="demonstration",
        interpretation="Resumen cientifico.",
        model_1_identity={
            "algorithm": "catboost",
            "run_id": "training_a",
            "model_sha256": "a" * 64,
        },
        model_2_identity={
            "algorithm": "random_forest",
            "run_id": "training_b",
            "model_sha256": "b" * 64,
        },
        model_1_metrics={"rmse": 5.0, "mae": 4.0, "r2": 0.4},
        model_2_metrics={"roc_auc": 0.6, "average_precision": 0.5},
        model_1_predictions=m1,
        model_2_predictions=m2,
        paired=paired,
        correlations=pd.DataFrame(
            [
                {
                    "relationship": "Li real <-> score M2",
                    "n": 1,
                    "pearson": None,
                    "spearman": None,
                }
            ]
        ),
        concordance=concordance,
        training_vs_external=pd.DataFrame(),
        overlap_audit={
            "status": "sin coincidencias",
            "sample_id_matches": 0,
            "coordinate_matches": 0,
        },
        input_info={"demonstration": {"source_name": "external"}},
        model_1_diagnostics={
            "out_of_domain_rows": 0,
            "missing_expected_columns": [],
        },
        model_2_diagnostics={
            "failed_cases": 0,
            "missing_feature_counts": {},
        },
        maps=[],
        figures=[],
        lithium_threshold_ppm=20.0,
        model_2_classification_threshold=0.088,
        runtime={"git_commit": "abc123"},
    )

    payload = destination.read_bytes()
    assert payload.startswith(b"%PDF")
    assert len(payload) > 1000


def test_satellite_input_preview_uses_four_column_grid_and_real_multiband_patches(
    tmp_path: Path,
):
    rows = []
    for index in range(10):
        patch = np.zeros((6, 8, 8), dtype=np.float32)
        gradient = np.linspace(
            0.0,
            1.0,
            64,
            dtype=np.float32,
        ).reshape(8, 8)
        patch[0] = gradient + index
        patch[1] = gradient.T + index
        patch[2] = np.flipud(gradient) + index
        patch_path = tmp_path / f"case_{index}.npy"
        np.save(patch_path, patch)
        rows.append(
            {
                "case_id": f"case_{index}",
                "image_path": str(patch_path),
                "sentinel_status": "ready",
            }
        )

    assert _satellite_preview_grid_shape(10) == (3, 4)

    destination = tmp_path / "sentinel_inputs.png"
    result = save_satellite_input_preview(
        pd.DataFrame(rows),
        destination,
    )

    assert result == destination
    assert destination.is_file()
    assert destination.stat().st_size > 1000


def test_lithium_interval_is_clamped_only_for_presentation():
    assert (
        nonnegative_interval(-6.94, 22.03, 2)
        == "0.00 a 22.03 ppm"
    )

    text = model_1_case_text(
        pd.Series(
            {
                "Li_icpms_predicted": 8.0,
                "Li_icpms_interval_low_q90": -6.94,
                "Li_icpms_interval_high_q90": 22.03,
                "out_of_training_range_fraction": 0.0,
            }
        )
    )
    assert "0.00 a 22.03 ppm" in text


def test_model_2_descriptive_category_is_distinct_from_operating_classification():
    row = pd.Series(
        {
            "prospectivity_score": 0.175,
            "priority": "baja",
            "operating_threshold": 0.088,
            "out_of_training_range_fraction": 0.0,
        }
    )
    text = model_2_case_text(row)

    assert "categoría descriptiva del score BAJA" in text
    assert "clasificación es POSITIVA" in text
    assert "(0.088)" in text
    assert operating_classification(0.175, 0.088) == "POSITIVA"

    integrated = integrated_case_text(
        pd.Series(
            {
                "concordance": "divergente_m2_alto",
                "model_1_out_of_training_range_fraction": 0.0,
                "model_2_out_of_training_range_fraction": 0.0,
            }
        )
    )
    assert "supera el umbral operativo del Modelo 2" in integrated
    assert "señal espacial/espectral elevada" not in integrated


def test_spatial_section_retains_coverage_in_academic_section():
    context = SimpleNamespace(
        title="LithiumScope - Demo",
        run_id="demo",
        mode="demonstration",
        model_1_predictions=pd.DataFrame(index=range(10)),
        model_2_predictions=pd.DataFrame(index=range(10)),
        paired=pd.DataFrame(index=range(10)),
        model_1_metrics={},
        model_2_metrics={},
        correlations=pd.DataFrame(),
        concordance=pd.DataFrame(),
        statistics={},
        overlap_audit=None,
        figures=(),
        maps=(),
    )
    story = build_spatial(context, build_styles())

    texts = [item.getPlainText() for item in story if hasattr(item, "getPlainText")]
    coverage = next(text for text in texts if text.startswith("El M1 y el M2 evaluaron"))
    assert "10 y 10 casos" in coverage and "10 se emparejaron" in coverage
    assert "no a una validaci\u00f3n definitiva" in coverage


def test_model_2_ood_count_uses_applicability_warning():
    frame = pd.DataFrame(
        [
            {"applicability_warning": "OUT_OF_DOMAIN"},
            {"applicability_warning": "OK"},
            {"applicability_warning": "OUT_OF_DOMAIN"},
        ]
    )
    assert _out_of_domain_count(frame) == 2

def test_integrated_summary_preserves_dynamic_evidence_in_prose():
    from lithiumscope.reporting.sections.integrated_summary import interpretation_paragraphs
    concordance = pd.DataFrame({
        "case_id": ["a", "b"], "concordance": ["concordante_alta", "divergente_m2_alto"],
        "prospectivity_score": [.4, .5], "Li_icpms_predicted": [24, 12],
    })
    context = SimpleNamespace(
        model_1_predictions=pd.DataFrame(index=range(10)),
        model_2_predictions=pd.DataFrame(index=range(10)),
        paired=pd.DataFrame(index=range(10)),
        model_1_metrics={"rmse": 2.905, "mae": 1.947, "r2": .844},
        model_2_metrics={"roc_auc": .375, "average_precision": .225, "balanced_accuracy": .5,
                         "precision": .2, "recall": 1., "f1": .333},
        concordance=concordance,
        correlations=pd.DataFrame([{"relationship": "Li real frente a Li predicho M1",
                                    "pearson": .953, "spearman": .939, "n": 10}]),
        statistics={"positive_count": 10, "score_count": 10,
                    "concordance_counts": {"concordante_alta": 1, "divergente_m2_alto": 9}},
        overlap_audit={"status": "independencia no verificada: faltan fuentes M2 expandidas",
                       "sample_id_matches": 0, "coordinate_matches": 0},
    )
    texts = list(interpretation_paragraphs(context))
    text = " ".join(texts)
    assert len(texts) == 7
    assert all(not t.startswith("-") and "\n" not in t for t in texts)
    for value in ("2.905", "1.947", "0.844", "0.375", "0.225", "0.500", "0.200",
                  "1.000", "0.333", "10 de 10", "0.953", "0.939", "9 con M2 alto y M1 bajo",
                  "independencia no verificada", "destac\u00f3 los siguientes casos: a"):
        assert value in text
    context.statistics["positive_count"] = 0
    assert "ausencia de positivos" in " ".join(interpretation_paragraphs(context))


def test_opening_combines_provenance_and_model_roles_in_one_paragraph():
    from lithiumscope.reporting.sections.opening import build_opening
    context = SimpleNamespace(
        paired=pd.DataFrame({"case_id": ["a", "b"]}), figures=(), mode="demonstration",
        input_info={"demonstration": {"source_repository": "siwill22/andes_paleoelevation"}},
    )
    story = build_opening(context, build_styles())
    intro = story[1].getPlainText()
    assert all(value in intro for value in ("2 casos", "siwill22", "Modelo 1", "Modelo 2", "Sentinel-2"))
    assert not hasattr(story[2], "getPlainText")

def test_summary_adapts_to_new_counts_metrics_and_missing_evidence():
    from lithiumscope.reporting.sections.integrated_summary import interpretation_paragraphs
    context = SimpleNamespace(
        mode="complete", model_1_predictions=pd.DataFrame(index=range(45)),
        model_2_predictions=pd.DataFrame(index=range(38)),
        paired=pd.DataFrame(index=range(31)),
        model_1_metrics={"rmse": 8.123, "mae": 4.567, "r2": .512},
        model_2_metrics={}, correlations=pd.DataFrame(), concordance=pd.DataFrame(),
        statistics={}, overlap_audit=None,
    )
    text = " ".join(interpretation_paragraphs(context))
    assert all(value in text for value in ("45 y 38 casos", "31 se emparejaron",
                                          "8.123", "4.567", "0.512",
                                          "no dispone de etiquetas"))
    assert "demostraci\u00f3n exploratoria" not in text
    assert "0.40" not in text and "0.70" not in text
    assert "auditor\u00eda de independencia" not in text
    assert "0.953" not in text
