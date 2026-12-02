"""Content contracts for the predictive report."""
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

from lithiumscope.reporting.rendering.styles import build_styles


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

def test_predictive_figures_and_references_use_only_prediction_evidence(tmp_path):
    from PIL import Image
    from lithiumscope.reporting.sections.figures import predictive_figures
    from lithiumscope.reporting.document.references import build_references
    paths = []
    for stem in ("model_2_score_by_case", "li_real_vs_model_1", "research_georoc_andes"):
        path = tmp_path / f"{stem}.png"
        Image.new("RGB", (32, 32)).save(path)
        paths.append(path)
    context = SimpleNamespace(
        figures=tuple(paths),
        input_info={"demonstration": {"source_repository": "siwill22/andes_paleoelevation",
                    "source_name": "Castro et al. 2021", "source_commit": "a"*40, "source_path": "datafiles/cases.csv"}},
        model_2_identity={"bands": ["B02"]}, model_2_predictions=pd.DataFrame(),
        runtime={"git_commit": "b"*40, "model_selection_evidence": {"oasis_m1": True}},
    )
    selected = list(predictive_figures(context, "association")) + list(predictive_figures(context, "retrospective"))
    assert [Path(image.filename).stem for image in selected] == ["model_2_score_by_case", "li_real_vs_model_1"]
    references = " ".join(item.getPlainText() for item in build_references(context, build_styles()))
    assert "Castro, A." in references and "10.1130/GES02338.1" in references
    assert "datafiles/cases.csv" in references
    assert "Sentinel-2" in references and "LithiumScope" in references
    assert "Memoria" not in references and "Saud" not in references


def test_case_prose_uses_recorded_values_and_actual_decision():
    from lithiumscope.reporting.sections.cases.predictive_cards import _case_paragraphs
    one = pd.Series({"Li_icpms_predicted": 18.863, "applicability_warning": "OUT_OF_DOMAIN"})
    two = pd.Series({"prospectivity_score": .432, "priority": "media",
                     "geographic_weight": .25,
                     "geographic_applicability_warning": "DISTANT_GEOGRAPHIC_REFERENCE"})
    integrated = pd.Series({"concordance": "divergente_m2_alto"})
    ranked = pd.DataFrame([{"case_id": "site-x", "_m1_position": 3, "_m1_valid": True, "_selected": True}])
    decision = SimpleNamespace(ranked=ranked, winner_id="site-x", status="EXPLORATORY")
    text = " ".join(_case_paragraphs(one, two, integrated, 19.703, decision, "site-x"))
    for value in ("18.863", "19.703", "0.840", "0.432", "25%", "percentil 95", "posición 3", "prioridad exploratoria"):
        assert value in text
    assert "cautela" not in text
    text = " ".join(_case_paragraphs(None, pd.Series({"prospectivity_score": float("nan")}),
                                    None, None, decision, "absent"))
    assert "abstención" in text and "prioridad exploratoria" not in text
    one["applicability_warning"] = "INSUFFICIENT_COORDINATE_EVIDENCE"
    text = " ".join(_case_paragraphs(one, two, integrated, 19.703, decision, "absent"))
    assert "no utilizable" in text and "supera su umbral" not in text


def test_conclusion_keeps_outcomes_distinct_and_technical_scope():
    from lithiumscope.reporting.sections.predictive_notes import build_predictive_notes
    from lithiumscope.reporting.sections.integrated_summary import retrospective_metrics
    context = SimpleNamespace(
        mode="demonstration",
        model_1_metrics={"r2": .844, "mae": 1.947, "rmse": 2.905},
        model_2_metrics={"roc_auc": .375, "precision": .2, "recall": 1., "tp": 2, "fp": 8, "tn": 0, "fn": 0},
        decision=SimpleNamespace(winner_id="spectral", status="EXPLORATORY",
                                 selected=pd.DataFrame({"case_id": ["chemical", "spectral"], "_m2_score": [.395, .432]}),
                                 retrospective={"best_observed_in_top3": "chemical"}),
        model_1_identity={}, model_2_identity={}, runtime={}, input_info={},
        model_2_predictions=pd.DataFrame(), lithium_threshold_ppm=22.25,
        model_2_classification_threshold=.309,
        overlap_audit={"status": "independencia no verificada"},
    )
    story = build_predictive_notes(context, build_styles())
    text = " ".join(p.getPlainText() for p in story)
    for value in ("Conclusiones del análisis predictivo", "0.844", "1.947", "0.432",
                  "spectral como prioridad exploratoria", "chemical ocupó el primer puesto",
                  "independencia no verificada", "Nota técnica"):
        assert value in text
    assert "8 falsos positivos" in " ".join(retrospective_metrics(context))
    context.model_1_metrics = {}
    context.model_2_metrics = {}
    context.decision.winner_id = None
    context.decision.reason = "Empate espectral."
    text = " ".join(p.getPlainText() for p in build_predictive_notes(context, build_styles()))
    assert "Empate espectral." in text and "0.844" not in text and "seleccionó spectral" not in text
