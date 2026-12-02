"""Predictive case profiles derived from recorded results and diagnostics."""
from __future__ import annotations

import math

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


def _numeric(row, key):
    try:
        value = float(_value(row, key))
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def _case_paragraphs(one, two, integrated, observed, decision, case_id):
    """Describe actual values; technical applicability remains visible in the table."""
    predicted = _numeric(one, "Li_icpms_predicted")
    score = _numeric(two, "prospectivity_score")
    valid_m1 = predicted is not None and predicted >= 0
    valid_m2 = score is not None and 0 <= score <= 1
    invalid = {"INSUFFICIENT_INPUT", "INVALID_PHYSICAL_PREDICTION", "INSUFFICIENT_COORDINATE_EVIDENCE", "ABSTAIN"}
    if valid_m1:
        text = f"La caracterización geoquímica produjo una estimación de {number(predicted)} ppm de litio."
        try:
            reference = float(observed)
        except (TypeError, ValueError):
            reference = math.nan
        if math.isfinite(reference) and reference >= 0:
            error = predicted - reference
            direction = "superior" if error > 0 else "inferior"
            text += (f" La estimación coincide con la medición de {number(reference)} ppm."
                     if error == 0 else
                     f" La diferencia absoluta respecto de los {number(reference)} ppm observados es "
                     f"de {number(abs(error))} ppm, con una estimación {direction} a la medición.")
        if _shown(one, "applicability_warning") in invalid:
            text += " El diagnóstico clasifica esta salida como no utilizable."
        yield text
    elif one is not None:
        yield "La caracterización geoquímica no produjo una concentración válida para este caso."
    if valid_m2:
        category = _shown(two, "priority").lower()
        text = f"El análisis espectral asignó un score de {number(score)}, de categoría {category}."
        weight = _numeric(two, "geographic_weight")
        if weight is not None and 0 <= weight <= 1:
            text += f" La puntuación incorpora {weight:.0%} de ponderación geográfica antes de la calibración."
        if _shown(two, "geographic_applicability_warning") == "DISTANT_GEOGRAPHIC_REFERENCE":
            text += " La distancia a la referencia más cercana supera el percentil 95 de desarrollo."
        if _shown(two, "applicability_warning") in invalid:
            text += " El diagnóstico clasifica esta salida como no utilizable."
        yield text
    elif two is not None:
        yield "El análisis espacial registra una abstención o una puntuación no disponible."
    ranked = getattr(decision, "ranked", pd.DataFrame())
    rows = ranked[ranked["case_id"].astype(str).eq(str(case_id))] if "case_id" in ranked else pd.DataFrame()
    text = ""
    if not rows.empty and "_m1_position" in rows and bool(rows.iloc[0].get("_m1_valid", False)):
        position = int(rows.iloc[0]["_m1_position"])
        text = f"El caso ocupa la posición {position} en el orden geoquímico."
        if getattr(decision, "winner_id", None) == str(case_id):
            label = {"EXPLORATORY": "exploratoria", "PROVISIONAL": "provisional"}.get(decision.status, "relativa")
            text += f" La comparación de los candidatos lo selecciona como prioridad {label}."
        elif bool(rows.iloc[0].get("_selected", False)):
            text += " Forma parte de la preselección para la comparación espectral."
    meanings = {
        "concordante_alta": "La concentración estimada y el score superan sus respectivas referencias.",
        "concordante_baja": "La concentración estimada y el score se sitúan por debajo de sus respectivas referencias.",
        "divergente_m1_alto": "La estimación geoquímica supera su referencia y el score espacial queda por debajo de su umbral.",
        "divergente_m2_alto": "El score espacial supera su umbral y la concentración estimada queda por debajo de la referencia geoquímica.",
    }
    if (valid_m1 and valid_m2 and _shown(one, "applicability_warning") not in invalid
            and _shown(two, "applicability_warning") not in invalid):
        meaning = meanings.get(_shown(integrated, "concordance"))
        if meaning:
            text = (text + " " + meaning).strip()
    if text:
        yield text


def _case_profile(case_id, one, two, integrated, styles, decision):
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
                        explanation="La tabla relaciona las estimaciones, las referencias observadas y las condiciones de entrada de cada modelo."))
    for text in _case_paragraphs(one, two, integrated, observed, decision, case_id):
        result.append(paragraph(text, body))
    return result


def build_predictive_cases(context, styles):
    story = [paragraph("Interpretación individual de los casos", styles["LS_H1"]),
             paragraph("Cada ficha caracteriza la muestra mediante sus antecedentes registrados, las estimaciones geoquímicas y la prioridad espacial. Los diagnósticos e intervalos acompañan la interpretación de los resultados.", styles["LS_Body"])]
    one, two, joined = (case_lookup(frame) for frame in
                        (context.model_1_predictions, context.model_2_predictions, context.concordance))
    for case_id in dict.fromkeys([*one, *two]):
        story.extend(_case_profile(case_id, one.get(case_id), two.get(case_id), joined.get(case_id), styles, context.decision))
    if not one and not two:
        story.append(paragraph("No se dispone de resultados individuales.", styles["LS_Body"]))
    return story
