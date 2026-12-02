"""Compact case profiles; preserve recorded geological interpretation."""
from __future__ import annotations

import re

import pandas as pd
from reportlab.lib.units import cm

from lithiumscope.reporting.rendering.formatting import fraction, interval_text, number
from lithiumscope.reporting.rendering.primitives import paragraph, table
from lithiumscope.reporting.sections.cases.case_cards import case_lookup


def _value(row, key):
    if row is None:
        return None
    value = row.get(key)
    return value if pd.notna(value) and str(value).strip() else None


def _shown(row, key):
    value = _value(row, key)
    return str(value) if value is not None else "N/D"


def _case_text(row, *, model):
    """Remove only known repeated boilerplate, keeping case-specific statements."""
    text = _value(row, "scientific_interpretation")
    if text is None:
        return ""
    common = (
        "Esta salida es una estimación predictiva y no sustituye",
        "El score es una prioridad relativa:",
        "La categoría descriptiva usa cortes fijos",
        "Según el umbral operativo del Modelo 2",
    )
    prefixes = common + (("El Modelo 1 estima ", "El intervalo empírico q90 asociado ") if model == 1 else
                         ("El Modelo 2 asigna un score de prioridad exploratoria de ",))
    return " ".join(sentence for sentence in re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚ])", str(text).strip())
                    if not sentence.startswith(prefixes))


def _case_profile(case_id, one, two, integrated, styles):
    body = styles["LS_Body"]
    result = [paragraph(f"Caso {case_id}", styles["LS_H2"])]
    # These are recorded sample fields, not new geological classifications.
    geology = []
    for key, label in (("Rock_type", "tipo de roca"), ("Geologycal_age", "edad geológica"),
                       ("Sample_type", "tipo de muestra"), ("Arc", "arco"), ("Domain", "dominio")):
        if (value := _value(one, key)) is not None:
            geology.append(f"{label}: {value}")
    coords = []
    for key, label in (("Longitude", "longitud"), ("Latitude", "latitud")):
        value = _value(one, key)
        if value is None:
            value = _value(integrated, key)
        if value is not None:
            coords.append(f"{label} {value}")
    result.append(paragraph("Contexto registrado: " + "; ".join(geology + coords) + "." if geology or coords
                            else "Se presentan las salidas disponibles y sus condiciones de aplicabilidad.", body))
    observed = _value(one, "Li_icpms")
    if observed is None:
        observed = _value(two, "Li_icpms")
    rows = [
        ["Dato", "Resultado"],
        ["Litio observado y estimado", f"Observado: {number(observed, 3)} ppm; M1: {number(_value(one, 'Li_icpms_predicted'), 3)} ppm"],
        ["Intervalo empírico q90 M1", interval_text(_value(one, "report_interval_low"), _value(one, "report_interval_high"), 3)],
        ["Aplicabilidad M1", f"{_shown(one, 'applicability_warning')}; fuera de rango: {fraction(_value(one, 'out_of_training_range_fraction'))}"],
        ["Prioridad M2", f"Score {number(_value(two, 'prospectivity_score'), 3)}; categoría {_shown(two, 'priority')}; clase {_shown(two, 'report_operating_class')}"],
        ["Aplicabilidad M2", f"{_shown(two, 'applicability_warning')}; fuera de rango: {fraction(_value(two, 'out_of_training_range_fraction'))}"],
    ]
    if two is not None and any(_value(two, k) is not None for k in ("sentinel_scene_id", "sentinel_cloud_cover", "sentinel_datetime")):
        rows.append(["Entrada Sentinel-2", f"{_shown(two, 'sentinel_datetime')}; nubosidad {number(_value(two, 'sentinel_cloud_cover'), 2)} %; escena {_shown(two, 'sentinel_scene_id')}"])
    result.append(table(rows, widths=[4.5*cm, 11.5*cm], title=f"Resultados y condiciones del caso {case_id}",
                        explanation="La concentración observada, cuando existe, se utiliza solo como referencia; los diagnósticos condicionan la lectura de las predicciones."))
    for row, model in ((one, 1), (two, 2), (integrated, 0)):
        text = _case_text(row, model=model)
        if text:
            result.append(paragraph(text, body))
    return result


def build_predictive_cases(context, styles):
    story = [paragraph("Interpretación individual de los casos", styles["LS_H1"]),
             paragraph("Cada ficha reúne los resultados geoquímicos y espaciales disponibles, sus límites de aplicabilidad y la interpretación registrada. No se asignan características geológicas que no consten en las entradas.", styles["LS_Body"])]
    one, two, joined = (case_lookup(frame) for frame in
                        (context.model_1_predictions, context.model_2_predictions, context.concordance))
    for case_id in dict.fromkeys([*one, *two]):
        story.extend(_case_profile(case_id, one.get(case_id), two.get(case_id), joined.get(case_id), styles))
    if not one and not two:
        story.append(paragraph("No se dispone de resultados individuales.", styles["LS_Body"]))
    return story
