"""One-page dynamic M1 -> M2 decision view for the existing ReportLab PDF."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from reportlab.lib.units import cm
from reportlab.platypus import Image, Spacer, Table, TableStyle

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


def _candidate_description(decision):
    """Describe the displayed order and actual decision without changing either."""
    positions = ("primera", "segunda", "tercera")
    entries = []
    for i, (_, row) in enumerate(decision.selected.iterrows()):
        status = ("aplicable" if bool(row["_m2_ok"]) else
                  "exploratorio" if bool(row.get("_m2_valid", False)) else "no disponible")
        score = _fmt(row["_m2_score"], 3)
        entries.append(f"la {positions[i]} corresponde a {row.case_id}, con score {score} y M2 {status}")
    text = "De izquierda a derecha, " + (", ".join(entries[:-1]) + " y " + entries[-1] if len(entries) > 1 else entries[0]) + "."
    if decision.winner_id:
        label = {"PROVISIONAL": "provisional", "EXPLORATORY": "exploratoria"}.get(decision.status, "relativa")
        text += f" El caso {decision.winner_id} obtuvo la prioridad {label}."
    else:
        text += f" Sin ganador justificable. {decision.reason}"
    applicable = decision.selected[decision.selected["_m2_ok"]]
    if decision.status == "EXPLORATORY" and len(applicable) == 1:
        text += f" Esta selección es exploratoria, pues solo {applicable.iloc[0].case_id} cumple las condiciones de aplicabilidad del M2."
    return text + " El score emplea los descriptores espectrales, no solo el RGB."


def _image_cards(decision, styles, previews, *, compact=False):
    selected = decision.selected
    size = 3.4 if compact else 3.6
    images = [_image_or_note(previews.get(str(row.case_id)), styles, size)
              for _, row in selected.iterrows()]
    count = len(images)
    aligned = Table([images], colWidths=[16.65 * cm / count] * count, hAlign="CENTER")
    aligned.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    aligned.academic_figure = (
        "Vistas RGB de los candidatos",
        _candidate_description(decision),
        "Imágenes Sentinel-2 de la ejecución; elaboración propia.",
    )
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
        paragraph("Etapa 2 - Comparación espectral", styles["LS_H2"]),
        paragraph(f"Regla M2: {decision.m2_rule}.", styles["LS_Body"]),
        _image_cards(decision, styles, getattr(context, "decision_previews", {})),
    ])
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
    story.append(_image_cards(decision, styles, getattr(context, "decision_previews", {}), compact=True))
    return story


def retrospective_paragraph(decision, styles):
    if decision.retrospective:
        retrospective = decision.retrospective
        observed = retrospective["best_observed_in_top3"]
        first = retrospective["m1_first_matches_observed"]
        winner = retrospective["m2_winner_matches_observed"]
        text = ("La comprobaci\u00f3n retrospectiva se realiza despu\u00e9s de la selecci\u00f3n. "
                f"El caso {observed} present\u00f3 la mayor concentraci\u00f3n de litio observada "
                "entre los candidatos preseleccionados. ")
        text += ("El primer puesto del M1 coincidi\u00f3 con ese resultado. " if first else
                 "El primer puesto del M1 no coincidi\u00f3 con ese resultado. ")
        if winner is None:
            text += "No fue posible comprobar el acierto de la prioridad asignada mediante M2. "
        elif winner:
            text += "La prioridad asignada mediante M2 coincidi\u00f3 con el caso de mayor concentraci\u00f3n observada. "
        else:
            text += "La prioridad asignada mediante M2 no coincidi\u00f3 con el caso de mayor concentraci\u00f3n observada. "
        text += ("Este contraste no permite atribuir una mejora al M2 sin evaluar ambos m\u00e9todos "
                 "en m\u00e1s conjuntos independientes. La independencia geogr\u00e1fica de la "
                 "demostraci\u00f3n no est\u00e1 certificada.")
        return paragraph(text, styles["LS_Body"])



def build_decision_details(context, styles, *, include_retrospective=True):
    decision = context.decision
    required = {"case_id", "_m1_ppm", "_m1_rank_score", "_m1_position", "_m2_score", "_m1_ok"}
    story = [paragraph(("Clasificación completa y comprobación retrospectiva" if include_retrospective else "Clasificación completa de los casos"), styles["LS_H1"]),
             paragraph("Se conserva el orden de todos los casos, incluidos los que no avanzaron a la comparación espectral. "
                       "El contraste con el litio observado se realiza después de seleccionar la prioridad y no modifica el resultado.",
                       styles["LS_Body"])]
    if not decision.ranked.empty and required <= set(decision.ranked.columns):
        story.append(ranking_table(decision, decision.ranked))
    if include_retrospective and decision.retrospective:
        story.append(retrospective_paragraph(decision, styles))
    return story
