"""M1 -> three -> M2 -> one: post-inference reproducible decision contracts."""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, PageBreak

from lithiumscope.core.scientific.decision import calculate_decision
from lithiumscope.reporting.sections.decision import build_decision_page
from lithiumscope.reporting.sections.spatial import build_spatial
from lithiumscope.reporting.rendering.styles import build_styles


def _cases():
    return pd.DataFrame({
        "case_id": [f"site-{i}" for i in range(10)],
        "Li_icpms_predicted": [11, 19, 30, 22, 8, 7, 3, 18, 21, 10],
        "Li_icpms_interval_low_q90": [1, 9, 20, 12, 0, 0, 0, 8, 11, 0],
        "Li_icpms": [100, 0, 5, 25, 0, 0, 0, 0, 0, 0],
        "prospectivity_score": [.2, .1, .3, .8, .7, .6, .5, .4, .9, .15],
        "model_1_applicability_warning": ["OK"] * 10,
        "model_2_applicability_warning": ["OK"] * 10,
    })


def test_independent_model_predictions_reduced_after_inference():
    result = calculate_decision(_cases())
    assert set(result.selected.case_id) == {"site-2", "site-3", "site-8"}
    assert result.winner_id == "site-8"
    assert result.status == "COMPARABLE"
    assert not result.retrospective["m2_winner_matches_observed"]
    assert result.m1_rule.startswith("cota inferior q90")


def test_true_lithium_never_controls_selection():
    source = _cases()
    first = calculate_decision(source)
    source["Li_icpms"] = np.arange(10, dtype=float) * 500
    second = calculate_decision(source)
    assert first.winner_id == second.winner_id
    assert first.selected.case_id.tolist() == second.selected.case_id.tolist()


def test_bad_m2_quality_blocks_highest_scoring_candidate():
    source = _cases()
    source.loc[source.case_id == "site-8", "model_2_applicability_warning"] = "OUT_OF_DOMAIN"
    result = calculate_decision(source)
    assert result.winner_id == "site-3"
    assert result.status == "PROVISIONAL"


def test_insufficient_m1_applicability_completes_exploratory_shortlist():
    source = _cases()
    source["model_1_applicability_warning"] = "OUT_OF_DOMAIN"
    source.loc[:1, "model_1_applicability_warning"] = "OK"
    result = calculate_decision(source)
    assert len(result.selected) == 3
    assert set(result.selected.case_id) == {"site-0", "site-1", "site-2"}
    assert result.status == "EXPLORATORY"
    assert result.winner_id == "site-2"


def test_m2_tie_or_insufficient_data_abstains():
    source = _cases()
    source.loc[source.case_id == "site-8", "prospectivity_score"] = .8
    assert calculate_decision(source).winner_id is None
    source.loc[source.case_id.isin(["site-2", "site-3"]), "model_2_applicability_warning"] = "OUT_OF_DOMAIN"
    assert calculate_decision(source).status == "ABSTAIN"
    source.loc[source.case_id == "site-8", "prospectivity_score"] = .9
    assert calculate_decision(source).status == "EXPLORATORY"


def test_missing_q90_switches_all_candidates_to_same_fallback():
    source = _cases().drop(columns="Li_icpms_interval_low_q90")
    result = calculate_decision(source)
    assert set(result.selected.case_id) == {"site-2", "site-3", "site-8"}
    assert "Li estimado M1" in result.m1_rule


def test_rendered_decision_is_dynamic_in_its_own_section(tmp_path):
    PdfReader = pytest.importorskip("pypdf").PdfReader

    def render(data, target):
        context = SimpleNamespace(
            title="LithiumScope - Demo",
            run_id="fixture",
            mode="demonstration",
            interpretation=(
                "INTERPRETACIÓN CIENTÍFICA INTEGRADA\n"
                "Pregunta del Modelo 1: datos\n"
                "Pregunta del Modelo 2: imágenes\n"
                "Cobertura de la ejecución:\n"
                "- Casos evaluados por Modelo 1: 10"
            ),
            figures=(),
            maps=(),
            paired=data,
            decision=calculate_decision(data),
        )
        from lithiumscope.reporting.document.structure import compose
        styles=build_styles()
        story=compose(build_spatial(context,styles)+build_decision_page(context,styles),styles)
        doc=SimpleDocTemplate(str(target),pagesize=A4,leftMargin=44,rightMargin=44,
                              topMargin=44,bottomMargin=45)
        doc.build(story)
        pages=[p.extract_text() for p in PdfReader(str(target)).pages]
        decision_page=next(i for i,t in enumerate(pages) if "Decisi\u00f3n integrada" in t)
        assert decision_page>0
        assert any("Cobertura de la ejecuci\u00f3n:" in t for t in pages[:decision_page])
        assert not any("Cobertura de la ejecuci\u00f3n:" in t for t in pages[decision_page:])
        return "\n".join(pages[decision_page:])

    first = render(_cases(), tmp_path / "first.pdf")
    changed = _cases()
    changed.loc[changed.case_id == "site-8", "prospectivity_score"] = .01
    second = render(changed, tmp_path / "second.pdf")
    assert "site-8 - PRIORIDAD" in first
    assert "site-3 - PRIORIDAD" in second
    assert first != second

    exploratory = _cases()
    exploratory["model_1_applicability_warning"] = "OUT_OF_DOMAIN"
    exploratory["model_2_applicability_warning"] = "OUT_OF_DOMAIN"
    exploratory.loc[exploratory.case_id == "site-3", "model_2_applicability_warning"] = "OK"
    third = render(exploratory, tmp_path / "exploratory.pdf")
    assert "Etapa 2 - Comparación espectral" in third
    assert "site-8 - PRIORIDAD" in third
    assert "Prioridad exploratoria: site-8" in third
    assert "Único M2 aplicable: site-3" in third

    unavailable = _cases()
    unavailable["model_1_applicability_warning"] = "INSUFFICIENT_INPUT"
    fourth = render(unavailable, tmp_path / "unavailable.pdf")
    assert "Etapa 2 - Comparación espectral" in fourth
    assert "Sin casos comparables." in fourth
    assert "PRIORIDAD" not in fourth



def test_all_m1_outside_domain_keeps_q90_and_compares_m2():
    source = _cases()
    source["model_1_applicability_warning"] = "OUT_OF_DOMAIN"
    source["model_2_applicability_warning"] = "OUT_OF_DOMAIN"
    source.loc[source.case_id == "site-3", "model_2_applicability_warning"] = "OK"
    result = calculate_decision(source)
    assert result.status == "EXPLORATORY"
    assert result.selected.case_id.tolist() == ["site-2", "site-3", "site-8"]
    assert result.winner_id == "site-8"
    assert result.m1_rule.startswith("cota inferior q90")
    assert result.selected["_m2_ok"].sum() == 1
    assert result.selected["_m1_ok"].sum() == 0


def test_invalid_predictions_and_missing_inputs_are_not_exploratory():
    source = _cases()
    source["model_1_applicability_warning"] = "INSUFFICIENT_INPUT"
    source.loc[2, "model_1_applicability_warning"] = "OUT_OF_DOMAIN"
    source.loc[3, "model_1_applicability_warning"] = "OK"
    source.loc[3, "Li_icpms_predicted"] = np.nan
    result = calculate_decision(source)
    assert result.selected.case_id.tolist() == ["site-2"]
    assert result.winner_id is None
    assert result.status == "ABSTAIN"
    story = build_decision_page(SimpleNamespace(decision=result), build_styles())
    assert any("Etapa 2" in getattr(item, "text", "") for item in story)


def test_no_valid_inputs_still_has_stage_two():
    source = _cases()
    source["model_1_applicability_warning"] = "INSUFFICIENT_INPUT"
    result = calculate_decision(source)
    assert result.status == "INSUFFICIENT"
    story = build_decision_page(SimpleNamespace(decision=result), build_styles())
    assert any("Etapa 2" in getattr(item, "text", "") for item in story)
