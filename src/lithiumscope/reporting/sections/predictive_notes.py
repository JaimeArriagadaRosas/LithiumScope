"""Predictive conclusions and concise technical provenance."""
from lithiumscope.reporting.document.references import training_source_paragraphs
from lithiumscope.reporting.rendering.formatting import number
from lithiumscope.reporting.rendering.primitives import paragraph


def build_predictive_notes(context, styles):
    body = styles["LS_Body"]
    result = [
        paragraph("Conclusiones del análisis predictivo", styles["LS_H1"]),
        paragraph("LithiumScope integra la caracterización geoquímica y el análisis espectral "
                  "para estimar concentraciones de litio y establecer prioridades de exploración "
                  "entre los sectores evaluados.", body),
    ]
    metrics = context.model_1_metrics
    values = []
    if number(metrics.get("r2")) != "N/D":
        values.append(f"un coeficiente de determinación de {number(metrics['r2'])}")
    if number(metrics.get("mae")) != "N/D":
        values.append(f"un error absoluto medio de {number(metrics['mae'])} ppm")
    if number(metrics.get("rmse")) != "N/D":
        values.append(f"un RMSE de {number(metrics['rmse'])} ppm")
    if values:
        result.append(paragraph("En los casos con referencia observada, el Modelo 1 obtuvo "
                                + " y ".join(values) + ". Estos indicadores cuantifican la correspondencia "
                                "entre las concentraciones estimadas y medidas.", body))
    decision = context.decision
    if decision.winner_id:
        status = {"EXPLORATORY": "exploratoria", "PROVISIONAL": "provisional"}.get(decision.status, "relativa")
        text = f"El procedimiento integrado seleccionó {decision.winner_id} como prioridad {status}."
        if not decision.selected.empty:
            winner = decision.selected[decision.selected["case_id"].astype(str).eq(str(decision.winner_id))]
            if not winner.empty and number(winner.iloc[0].get("_m2_score")) != "N/D":
                text += f" Su score M2 fue de {number(winner.iloc[0]['_m2_score'])}."
            first = str(decision.selected.iloc[0].case_id)
            if first != decision.winner_id:
                text += f" {first} ocupó el primer puesto en la preselección geoquímica."
        observed = decision.retrospective.get("best_observed_in_top3")
        if observed:
            text += f" {observed} presentó la mayor concentración observada entre los candidatos."
        result.append(paragraph(text, body))
    else:
        result.append(paragraph("La ejecución registró las estimaciones disponibles y el estado de la selección: "
                                + str(decision.reason or "sin prioridad asignada."), body))
    result.append(paragraph("El ordenamiento de los casos y sus perfiles cuantitativos orientan la "
                            "caracterización de sectores de interés y la planificación de actividades de exploración.", body))
    result.append(paragraph("Procedencia de la ejecución", styles["LS_H2"]))
    result.append(paragraph("Nota técnica: la concentración se expresa en ppm y el score representa prioridad relativa, distinta de una probabilidad de yacimiento. "
                            "Los diagnósticos de aplicabilidad acompañan cada predicción; la comprobación "
                            "geológica y de laboratorio corresponde a la evaluación posterior.", body))
    thresholds = []
    if context.lithium_threshold_ppm is not None:
        thresholds.append(f"concentración experimental de referencia de {number(context.lithium_threshold_ppm, 3)} ppm")
    if context.model_2_classification_threshold is not None:
        thresholds.append(f"umbral operativo M2 de {number(context.model_2_classification_threshold, 3)}")
    if thresholds:
        result.append(paragraph("La ejecución utiliza " + " y ".join(thresholds) + ". Las categorías descriptivas del score y la clase operativa se registran por separado.", body))
    audit = context.overlap_audit
    if audit:
        result.append(paragraph(f"Auditoría de independencia: {str(audit.get('status', 'no determinada')).rstrip('.')}. Los indicadores corresponden a los casos evaluados.", body))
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
