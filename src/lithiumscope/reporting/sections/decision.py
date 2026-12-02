"""One-page dynamic M1 -> M2 decision view for the existing ReportLab PDF."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from reportlab.lib.units import cm
from reportlab.platypus import Image, KeepTogether, Spacer, Table, TableStyle

from lithiumscope.reporting.rendering.primitives import paragraph, table


def _fmt(value, digits: int = 2) -> str:
    try:
        number = float(value)
    except (ValueError, TypeError):
        return "N/D"
    return f"{number:.{digits}f}" if np.isfinite(number) else "N/D"


def _image_or_note(path_value, styles, size=3.6):
    if path_value is None:
        return paragraph("Vista RGB no disponible o sin orden de bandas documentado.", styles["LS_Small"])
    path = Path(path_value)
    if path.suffix.lower() != ".png" or not path.is_file():
        return paragraph("Vista RGB preparada no disponible.", styles["LS_Small"])
    return Image(str(path), width=size * cm, height=size * cm)


def _image_cards(selected: pd.DataFrame, winner_id: str | None, styles, previews, *, compact=False):
    cards = []
    for _, row in selected.iterrows():
        case_id = str(row.case_id)
        winner = case_id == winner_id
        heading = paragraph(
            f"{case_id} - {'PRIORIDAD' if winner else 'CANDIDATO'}",
            styles["LS_Small"],
        )
        score = _fmt(row["_m2_score"], 3)
        status = ("M2 aplicable" if bool(row["_m2_ok"]) else
                  "M2 exploratorio" if bool(row.get("_m2_valid", False)) else "M2 no disponible")
        contents = [[heading], [_image_or_note(previews.get(case_id), styles, 2.4 if compact else 3.6)], [
            paragraph(f"Score M2: {score}", styles["LS_Small"])
        ], [paragraph(status, styles["LS_Small"])]]
        card = Table(contents, colWidths=[5.35 * cm], hAlign="CENTER")
        card.setStyle(TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 1 if compact else 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 1 if compact else 3),
        ]))
        cards.append(card)
    while len(cards) < 3:
        cards.append("")
    aligned = Table([cards[:3]], colWidths=[5.55 * cm] * 3, hAlign="CENTER")
    aligned.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    aligned.academic_figure = ("Vistas RGB de los candidatos priorizados", "Las vistas RGB permiten comparar visualmente los parches de los casos preseleccionados, pero no sustituyen los descriptores espectrales de M2.", "Elaboraci\u00f3n propia a partir de las im\u00e1genes Sentinel-2 de la ejecuci\u00f3n.")
    return aligned


def ranking_table(decision, ranked, *, summary=False):
    top_ids = set(decision.selected.case_id.astype(str)) if not decision.selected.empty else set()
    rows = [[
        "Candidato", "Li M1 (ppm)", "Cota M1 (ppm)" if decision.m1_rule.startswith("cota inferior") else "Ranking M1 (ppm)",
        "Posición M1", "Score M2", "Resultado",
    ]]
    for _, item in ranked.iterrows():
        case_id = str(item.case_id)
        if case_id == decision.winner_id:
            result = "Prioridad explor." if decision.status == "EXPLORATORY" else "Prioridad M2"
        elif case_id in top_ids:
            result = "Top M1" if bool(item["_m1_ok"]) else "Top M1 (explor.)"
        elif not bool(item.get("_m1_valid", False)):
            result = "M1 no utilizable"
        elif not bool(item["_m1_ok"]):
            result = "M1 fuera dominio"
        else:
            result = "-"
        rows.append([
            case_id, _fmt(item["_m1_ppm"]),
            _fmt(item["_m1_rank_score"]),
            str(int(item["_m1_position"])),
            _fmt(item["_m2_score"], 3),
            result,
        ])
    return table(
        rows, title=("Candidatos preseleccionados" if summary else "Clasificaci\u00f3n geoqu\u00edmica completa"), explanation='Las posiciones y cotas reflejan la regla del M1; el resultado conserva la clasificación de aplicabilidad y distingue la selección exploratoria.', widths=[
            2.7 * cm, 2.7 * cm, 3.1 * cm, 2.3 * cm, 2.8 * cm, 3.0 * cm
        ], font_size=7.0,
    )


def build_decision_page(context, styles, *, summary=False) -> list:
    """No static candidate IDs, positions, scores, images or winners."""
    if summary:
        return build_decision_summary(context, styles)
    decision = context.decision
    n_cases = len(decision.ranked)
    story = [
        paragraph("Decisión integrada: de candidatos a una prioridad", styles["LS_H1"]),
        paragraph(
            f"De {n_cases} casos emparejados, el informe interpreta las predicciones "
            "ya calculadas de ambos modelos. No reentrena, ajusta ni combina "
            "características entre estimadores.", styles["LS_Small"],
        ),
        paragraph("Etapa 1 - Preselección por Modelo 1", styles["LS_H2"]),
    ]
    required = {"case_id", "_m1_ppm", "_m1_rank_score", "_m1_position", "_m2_score", "_m1_ok"}
    if decision.ranked.empty or not required <= set(decision.ranked.columns):
        story.extend([paragraph(decision.reason, styles["LS_Body"]),
                      paragraph("Etapa 2 - Comparación espectral", styles["LS_H2"]),
                      paragraph("Sin casos comparables.", styles["LS_Small"])])
        return story

    story.append(ranking_table(decision, decision.ranked))
    story.append(Spacer(1, 0.12 * cm))
    story.append(paragraph(
        f"Regla M1: {decision.m1_rule}. Se priorizan casos aplicables; "
        "se completa con estimaciones exploratorias. Li observado no interviene.",
        styles["LS_Small"],
    ))
    if decision.selected.empty:
        story.extend([
            paragraph("Etapa 2 - Comparación espectral", styles["LS_H2"]),
            paragraph(decision.reason, styles["LS_Small"]),
            paragraph("Sin casos comparables.", styles["LS_Small"]),
        ])
        return story

    story.extend([
        paragraph("Etapa 2 - Comparación espectral de las tres imágenes" if len(decision.selected)==3 else f"Etapa 2 - Comparación espectral ({len(decision.selected)} casos)", styles["LS_H2"]),
        _image_cards(decision.selected, decision.winner_id, styles, getattr(context, "decision_previews", {}), compact=False),
        paragraph(
            "Las imágenes RGB son vistas ilustrativas; el score M2 procede "
            "de los descriptores espectrales declarados por el modelo, no solo del RGB.",
            styles["LS_Small"],
        ),
        Spacer(1, 0.10 * cm),
    ])
    heading = (
        f"Prioridad { {'PROVISIONAL': 'provisional', 'EXPLORATORY': 'exploratoria'}.get(decision.status, 'relativa')}: "
        f"{decision.winner_id}"
        if decision.winner_id else "Sin ganador justificable"
    )
    story.append(paragraph(heading, styles["LS_H2"]))
    story.append(paragraph(f"Regla M2: {decision.m2_rule}.", styles["LS_Small"]))
    applicable = decision.selected[decision.selected["_m2_ok"]]
    if decision.status == "EXPLORATORY" and len(applicable) == 1:
        story.append(paragraph(f"Único M2 aplicable: {applicable.iloc[0].case_id}.", styles["LS_Small"]))
    if decision.winner_id is None:
        story.append(paragraph(decision.reason, styles["LS_Small"]))
    if decision.retrospective:
        story.append(retrospective_paragraph(decision, styles))
    return story

def build_decision_summary(context, styles):
    """A bounded decision view: the full ten-row audit follows separately."""
    decision = context.decision
    count = len(decision.ranked)
    heading = "Decisión integrada: de candidatos a una prioridad"
    story = [paragraph(heading, styles["LS_H1"]),
             paragraph(f"De los {count} casos emparejados, el M1 establece la preselección y el M2 "
                       "examina la prioridad relativa. Las predicciones ya calculadas se conservan; "
                       "el litio observado no participa en la decisión.", styles["LS_Body"]),
             paragraph("Etapa 1 - Preselección por Modelo 1", styles["LS_H2"]),
             paragraph(f"Regla M1: {decision.m1_rule}. Se distingue la aplicabilidad de las estimaciones exploratorias.",
                       styles["LS_Body"])]
    required = {"case_id", "_m1_ppm", "_m1_rank_score", "_m1_position", "_m2_score", "_m1_ok"}
    if decision.selected.empty or not required <= set(decision.selected.columns):
        return story + [paragraph("Etapa 2 - Comparación espectral", styles["LS_H2"]),
                        paragraph(decision.reason or "Sin casos comparables.", styles["LS_Body"])]
    grid = ranking_table(decision, decision.selected, summary=True)
    grid.academic_explanation = "Se conserva el orden de preselección; la clasificación completa se presenta a continuación."
    story.append(grid)
    story.append(paragraph("Etapa 2 - Comparación espectral", styles["LS_H2"]))
    story.append(paragraph(f"Regla M2: {decision.m2_rule}.", styles["LS_Body"]))
    cards = _image_cards(decision.selected, decision.winner_id, styles,
                         getattr(context, "decision_previews", {}), compact=True)
    cards.academic_figure = ("Vistas RGB de los candidatos",
                             "El score emplea los descriptores espectrales, no solo el RGB.",
                             "Imágenes Sentinel-2 de la ejecución; elaboración propia.")
    story.append(cards)
    if decision.winner_id:
        label = {"PROVISIONAL": "provisional", "EXPLORATORY": "exploratoria"}.get(decision.status, "relativa")
        conclusion = f"Prioridad {label}: {decision.winner_id}."
    else:
        conclusion = f"Sin ganador justificable. {decision.reason}"
    applicable = decision.selected[decision.selected["_m2_ok"]]
    if decision.status == "EXPLORATORY" and len(applicable) == 1:
        conclusion += f" Único M2 aplicable: {applicable.iloc[0].case_id}."
    story.append(paragraph(conclusion, styles["LS_Body"]))
    return story


def retrospective_paragraph(decision, styles):
    if decision.retrospective:
        retrospective = decision.retrospective
        return paragraph(
            "Comprobación retrospectiva (sin influir en la selección): "
            f"mayor Li observado entre los tres = "
            f"{retrospective['best_observed_in_top3']}; "
            f"acierto del primer puesto M1 = "
            f"{'sí' if retrospective['m1_first_matches_observed'] else 'no'}; "
            f"acierto tras priorizar con M2 = "
            f"{('N/D' if retrospective['m2_winner_matches_observed'] is None else 'sí' if retrospective['m2_winner_matches_observed'] else 'no')}. "
            "No se atribuye ganancia al M2 sin comparar ambos métodos en "
            "más conjuntos independientes. La independencia "
            "geográfica de la demostración no está certificada.",
            styles["LS_Small"],
        )


def build_decision_details(context, styles):
    decision = context.decision
    required = {"case_id", "_m1_ppm", "_m1_rank_score", "_m1_position", "_m2_score", "_m1_ok"}
    story = [paragraph("Clasificación completa y comprobación retrospectiva", styles["LS_H1"]),
             paragraph("Se conserva el orden de todos los casos, incluidos los que no avanzaron a la comparación espectral. "
                       "El contraste con el litio observado se realiza después de seleccionar la prioridad y no modifica el resultado.",
                       styles["LS_Body"])]
    if not decision.ranked.empty and required <= set(decision.ranked.columns):
        story.append(ranking_table(decision, decision.ranked))
    if decision.retrospective:
        story.append(retrospective_paragraph(decision, styles))
    return story
