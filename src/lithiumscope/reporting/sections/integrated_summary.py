"""Concise report prose from recorded scientific evidence."""
from __future__ import annotations

from lithiumscope.reporting.rendering.formatting import number


def interpretation_paragraphs(context):
    n1, n2, paired = map(len, (context.model_1_predictions, context.model_2_predictions, context.paired))
    coverage = (f"El M1 y el M2 evaluaron {n1} y {n2} casos, respectivamente, "
                f"de los cuales {paired} se emparejaron para el análisis conjunto.")
    if min(n1, n2) < 30:
        scope = "una demostraci\u00f3n exploratoria" if getattr(context, "mode", None) == "demonstration" else "una evaluaci\u00f3n exploratoria"
        coverage += f" El tama\u00f1o muestral limita el alcance a {scope}, no a una validaci\u00f3n definitiva."
    yield coverage

    one, two = context.model_1_metrics, context.model_2_metrics
    if one:
        yield (f"En la evaluación con concentraciones de referencia, el M1 obtuvo un RMSE de "
               f"{number(one.get('rmse'))} ppm, un MAE de {number(one.get('mae'))} ppm "
               f"y un R² de {number(one.get('r2'))}.")
    else:
        yield "El M1 no dispone de métricas externas con concentraciones de referencia suficientes."
    if two:
        text = (f"Con etiquetas derivadas del umbral experimental, el M2 obtuvo un ROC-AUC de "
                f"{number(two.get('roc_auc'))}, una precisión promedio de {number(two.get('average_precision'))} "
                f"y una exactitud balanceada de {number(two.get('balanced_accuracy'))}. "
                f"La precisión fue {number(two.get('precision'))}, la sensibilidad "
                f"{number(two.get('recall'))} y el F1 {number(two.get('f1'))}.")
        positives = context.statistics.get("positive_count")
        scores = context.statistics.get("score_count")
        if positives is not None and scores is not None:
            text += f" El umbral operativo clasificó {positives} de {scores} casos con puntuación válida como positivos."
        text += " Esta clasificación es distinta de las categorías descriptivas baja, media y alta."
        if positives == 0:
            text += " Las métricas de ordenamiento deben interpretarse por separado de la ausencia de positivos."
        yield text
    else:
        yield "El M2 no dispone de etiquetas de referencia suficientes para calcular métricas externas."

    concordance = context.concordance
    if not concordance.empty and "concordance" in concordance:
        counts = context.statistics["concordance_counts"]
        text = (f"El análisis conjunto registró {counts.get('concordante_alta', 0)} casos de concordancia alta "
                f"y {counts.get('concordante_baja', 0)} de concordancia baja. Las divergencias fueron "
                f"{counts.get('divergente_m1_alto', 0)} con M1 alto y M2 bajo, y "
                f"{counts.get('divergente_m2_alto', 0)} con M2 alto y M1 bajo.")
        top = concordance[concordance["concordance"] == "concordante_alta"]
        if not top.empty and {"case_id", "prospectivity_score", "Li_icpms_predicted"} <= set(top.columns):
            names = ", ".join(top.sort_values(["prospectivity_score", "Li_icpms_predicted"],
                                             ascending=False)["case_id"].astype(str).head(5))
            text += f" La evidencia convergente destacó los siguientes casos: {names}."
        yield text

    correlations = context.correlations
    if not correlations.empty and "pearson" in correlations:
        valid = correlations.dropna(subset=["pearson"])
        if not valid.empty:
            strongest = valid.iloc[valid["pearson"].abs().argmax()]
            yield (f"La asociación más marcada por Pearson correspondió a {strongest['relationship']}, "
                   f"con coeficientes de Pearson y Spearman de {number(strongest['pearson'])} "
                   f"y {number(strongest['spearman'])}, respectivamente, en {int(strongest['n'])} casos. "
                   "Esta relación estadística no establece causalidad.")

    audit = context.overlap_audit
    if audit:
        yield (f"La auditoría de independencia registró {audit.get('sample_id_matches', 'N/D')} "
               f"coincidencias de identificador y {audit.get('coordinate_matches', 'N/D')} por coordenadas. "
               f"Estado de la verificación: {str(audit.get('status', 'desconocido')).rstrip('.')}. "
               "La ausencia de coincidencias detectadas no certifica por sí sola la independencia.")

    yield ("La integración orienta la priorización exploratoria. No confirma un recurso ni sustituye "
           "las mediciones ICP-MS o la evaluación geológica, mineralógica y de terreno.")
