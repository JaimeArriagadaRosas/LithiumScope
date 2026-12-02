"""Common limitations and concise provenance of the inference run."""
from lithiumscope.reporting.document.references import training_source_paragraphs
from lithiumscope.reporting.rendering.formatting import number
from lithiumscope.reporting.rendering.primitives import paragraph


def build_predictive_notes(context, styles):
    body = styles["LS_Body"]
    result = [
        paragraph("Conclusiones y limitaciones", styles["LS_H1"]),
        paragraph("Las dos salidas apoyan la selección preliminar de sectores para revisión o nuevo muestreo. La concentración estimada no sustituye una medición ICP-MS, y la prioridad relativa no representa una probabilidad de yacimiento. La interpretación requiere considerar las advertencias de aplicabilidad y contrastar los resultados con antecedentes geológicos, mineralógicos y de terreno.", body),
    ]
    decision = context.decision
    if decision.winner_id:
        status = {"EXPLORATORY": "exploratoria", "PROVISIONAL": "provisional"}.get(decision.status, "relativa")
        result.append(paragraph(f"La prioridad {status} corresponde a {decision.winner_id}, conforme a las reglas de selección descritas. No se extiende esta decisión a sectores que no fueron evaluados.", body))
    else:
        result.append(paragraph("No se identificó una prioridad justificable con la evidencia disponible. " + str(decision.reason or ""), body))
    thresholds = []
    if context.lithium_threshold_ppm is not None:
        thresholds.append(f"concentración experimental de referencia de {number(context.lithium_threshold_ppm, 3)} ppm")
    if context.model_2_classification_threshold is not None:
        thresholds.append(f"umbral operativo M2 de {number(context.model_2_classification_threshold, 3)}")
    if thresholds:
        result.append(paragraph("La ejecución utiliza " + " y ".join(thresholds) + ". Las categorías descriptivas del score son distintas de la clasificación operativa.", body))
    audit = context.overlap_audit
    if audit:
        result.append(paragraph(f"Independencia de los casos: {str(audit.get('status', 'no determinada')).rstrip('.')}. Las coincidencias detectadas no bastan para certificar independencia geográfica.", body))
    result.append(paragraph("Procedencia de la ejecución", styles["LS_H2"]))
    identities = []
    for label, identity in (("M1", context.model_1_identity), ("M2", context.model_2_identity)):
        if identity:
            identities.append(f"{label}: {identity.get('algorithm', 'N/D')}, {identity.get('run_id', 'N/D')}")
    result.append(paragraph("Modelos utilizados: " + "; ".join(identities) + "." if identities else "No se dispone de identificadores de modelos.", body))
    commit = context.runtime.get("git_commit")
    if commit:
        result.append(paragraph(f"Revisión del software: {commit}. Los hashes, configuraciones y registros completos se conservan en el manifiesto de predicción y la evidencia científica correspondiente.", body))
    result.extend(paragraph(text, body) for text in training_source_paragraphs(context))
    return result
