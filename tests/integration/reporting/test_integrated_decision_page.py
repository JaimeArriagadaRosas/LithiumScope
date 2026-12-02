"""M1 -> three -> M2 -> one: post-inference reproducible decision contracts."""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, PageBreak

from lithiumscope.core.scientific.integration.decision import calculate_decision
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
            model_1_predictions=data,
            model_2_predictions=data,
            model_1_metrics={},
            model_2_metrics={},
            correlations=data.iloc[0:0],
            concordance=data.iloc[0:0],
            statistics={},
            overlap_audit=None,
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
        assert any("El M1 y el M2 evaluaron 10 y 10 casos" in t for t in pages[:decision_page])
        assert not any("El M1 y el M2 evaluaron 10 y 10 casos" in t for t in pages[decision_page:])
        return " ".join(" ".join(pages[decision_page:]).split())

    first = render(_cases(), tmp_path / "first.pdf")
    changed = _cases()
    changed.loc[changed.case_id == "site-8", "prospectivity_score"] = .01
    second = render(changed, tmp_path / "second.pdf")
    assert "El caso site-8 obtuvo la prioridad relativa" in first
    assert "El caso site-3 obtuvo la prioridad relativa" in second
    assert first != second

    exploratory = _cases()
    exploratory["model_1_applicability_warning"] = "OUT_OF_DOMAIN"
    exploratory["model_2_applicability_warning"] = "OUT_OF_DOMAIN"
    exploratory.loc[exploratory.case_id == "site-3", "model_2_applicability_warning"] = "OK"
    third = render(exploratory, tmp_path / "exploratory.pdf")
    assert "Etapa 2 - Comparación espectral" in third
    assert "El caso site-8 obtuvo la prioridad exploratoria" in third
    assert "site-3 es el único candidato con diagnóstico M2 aplicable" in third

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

def test_opening_and_decision_occupy_first_two_content_pages(tmp_path):
    from PIL import Image as RasterImage
    from lithiumscope.reporting.document.cover import build_cover
    from lithiumscope.reporting.document.contents import build_contents
    from lithiumscope.reporting.document.structure import compose
    from lithiumscope.reporting.rendering.pagination import AcademicDocument
    from lithiumscope.reporting.sections.opening import build_opening
    from lithiumscope.reporting.sections.decision import build_decision_details

    PdfReader = pytest.importorskip("pypdf").PdfReader
    data = _cases()
    # Match the aspect ratio of the ten-case grid, without any real images.
    preview = tmp_path / "sentinel_inputs.png"
    RasterImage.new("RGB", (1200,780), (220,225,220)).save(preview)
    tiles = {}
    for identity in data.case_id:
        path = tmp_path / f"{identity}.png"
        RasterImage.new("RGB", (100,100), (120,150,130)).save(path)
        tiles[identity] = path
    context = SimpleNamespace(title="LithiumScope - Demo", run_id="synthetic_test",
        mode="demonstration", paired=data, figures=(preview,), decision=calculate_decision(data),
        decision_previews=tiles, input_info={"demonstration":{"source_repository":"siwill22/andes_paleoelevation"}})
    styles = build_styles()
    raw = (build_opening(context, styles) + build_decision_page(context, styles, summary=True)
           + build_decision_details(context, styles))
    path = tmp_path / "opening.pdf"
    AcademicDocument(str(path)).multiBuild(build_cover(context, styles) + build_contents(styles) + compose(raw, styles))
    pages = [p.extract_text() for p in PdfReader(str(path)).pages]
    assert "Fecha de generaci\u00f3n:" in pages[0] and "synthetic_test" in pages[0]
    assert "\u00cdndice de figuras" in pages[2] and "Figura 1.1." in pages[2]
    assert "Figura 2.1." in pages[2]
    assert "\u00cdndice de tablas" in pages[3] and "Tabla 2.1." in pages[3] and "Tabla 3.1." in pages[3]
    assert "1. Casos de evaluaci\u00f3n" in pages[4]
    assert "Figura 1.1." in pages[4]
    assert "2. Decisi\u00f3n integrada" in pages[5]
    assert "site-8 - PRIORIDAD" not in pages[5]
    assert "Score M2:" not in pages[5]
    assert "De izquierda a derecha" in pages[5]
    assert "El caso site-8 obtuvo la prioridad relativa" in " ".join(pages[5].split())
    assert "3. Clasificaci\u00f3n completa" in pages[6]
    assert all(identity in pages[6] for identity in data.case_id)
    assert "La comprobaci\u00f3n retrospectiva se realiza" in pages[6]

def test_candidate_figure_has_only_images_and_one_ordered_explanation(tmp_path):
    from pathlib import Path
    from PIL import Image as RasterImage
    from reportlab.platypus import Image
    from lithiumscope.reporting.sections.decision import _image_cards
    from lithiumscope.reporting.document.structure import numbered_block
    from lithiumscope.reporting.document.numbering import Numbering

    data = _cases()
    data["model_2_applicability_warning"] = "OUT_OF_DOMAIN"
    data.loc[data.case_id == "site-2", "model_2_applicability_warning"] = "OK"
    decision = calculate_decision(data)
    tiles = {}
    for identity in decision.selected.case_id:
        path = tmp_path / f"{identity}.png"
        RasterImage.new("RGB", (100,100)).save(path)
        tiles[identity] = path
    styles = build_styles()
    figure = _image_cards(decision, styles, tiles, compact=True)
    cells = figure._cellvalues[0]
    assert len(cells) == len(decision.selected)
    assert all(isinstance(cell, Image) for cell in cells)
    assert [Path(cell.filename).stem for cell in cells] == decision.selected.case_id.tolist()
    counter = Numbering(section=2)
    text = numbered_block(figure, counter, styles)[-1].getPlainText()
    assert text.startswith("La Figura 2.1")
    assert all(f"{position} corresponde a {identity}" in text
               for position, identity in zip(("primera", "segunda", "tercera"), decision.selected.case_id))
    assert f"El caso {decision.winner_id} obtuvo la prioridad exploratoria" in text
    assert "site-2" in text and "M2 aplicable" in text
    assert "M2 exploratorio" in text
