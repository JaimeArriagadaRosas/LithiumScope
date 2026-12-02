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



def predictive_paragraphs(context):
    """Interpret the current cases, not the development performance."""
    n1, n2, paired = map(len, (context.model_1_predictions, context.model_2_predictions, context.paired))
    yield (f"Se evaluaron {n1} casos con el M1 y {n2} con el M2; {paired} cuentan con ambas salidas. "
           "La concentración estimada caracteriza la dimensión geoquímica y el score caracteriza la prioridad espacial.")
    stats = context.statistics
    scores, positives = stats.get("score_count"), stats.get("positive_count")
    counts = stats.get("concordance_counts", {})
    text = []
    if scores is not None and positives is not None:
        text.append(f"El umbral operativo del M2 clasificó {positives} de {scores} puntuaciones válidas como positivas, independientemente de su categoría descriptiva.")
    if counts:
        text.append(f"El análisis registró {counts.get('concordante_alta', 0)} casos de concordancia alta y {counts.get('concordante_baja', 0)} de concordancia baja, "
                    f"junto con {counts.get('divergente_m1_alto', 0)} divergencias con M1 alto y {counts.get('divergente_m2_alto', 0)} con M2 alto.")
        top = context.concordance
        if {"case_id", "concordance"} <= set(top.columns):
            names = top.loc[top["concordance"] == "concordante_alta", "case_id"].astype(str).tolist()
            if names:
                text.append("La evidencia convergente destacó " + ", ".join(names) + ".")
    if text:
        yield " ".join(text)
    warnings = []
    for label, frame in (("M1", context.model_1_predictions), ("M2", context.model_2_predictions)):
        if "applicability_warning" in frame:
            values = frame["applicability_warning"].dropna().astype(str).str.upper()
            warnings.append(f"{label}: {int(values.ne('OK').sum())} de {len(values)} casos con diagnóstico distinto de OK")
    if warnings:
        yield "Diagnóstico de aplicabilidad (" + "; ".join(warnings) + "). Los gráficos y las fichas detallan la cobertura del dominio de cada caso."


def retrospective_metrics(context):
    """Only metrics supported by this execution and its reference observations."""
    yield ("Cuando existen mediciones o etiquetas de referencia, se comparan con las predicciones ya obtenidas. "
           "Los indicadores cuantifican la correspondencia de las predicciones con las referencias de esta ejecución.")
    for label, metrics, keys in (
        ("M1", context.model_1_metrics, (("rmse", "RMSE", " ppm"), ("mae", "MAE", " ppm"), ("r2", "R²", ""))),
        ("M2", context.model_2_metrics, (("roc_auc", "ROC-AUC", ""), ("average_precision", "precisión promedio", ""),
          ("balanced_accuracy", "exactitud balanceada", ""), ("precision", "precisión", ""), ("recall", "sensibilidad", ""), ("f1", "F1", ""))),
    ):
        values = [f"{name} de {number(metrics[key])}{unit}" for key, name, unit in keys
                  if key in metrics and number(metrics[key]) != "N/D"]
        if values:
            reference = "con concentraciones de referencia" if label == "M1" else "con etiquetas derivadas del umbral experimental"
            text = f"En los casos {reference}, {label} obtuvo " + ", ".join(values) + "."
            if label == "M1" and number(metrics.get("mae")) != "N/D":
                text += " El MAE resume la magnitud media de las diferencias en ppm."
            if label == "M2" and all(number(metrics.get(k), 0) != "N/D" for k in ("tp", "fp", "tn", "fn")):
                text += (f" La clasificación registró {number(metrics['tp'], 0)} verdaderos positivos, "
                         f"{number(metrics['fp'], 0)} falsos positivos, {number(metrics['tn'], 0)} verdaderos negativos "
                         f"y {number(metrics['fn'], 0)} falsos negativos.")
            yield text

def predictive_associations(context):
    correlations = context.correlations
    if not {"relationship", "pearson", "spearman", "n"} <= set(correlations.columns):
        return
    labels = {"Li real frente a Li predicho M1", "Li real frente a score M2", "Li predicho M1 frente a score M2"}
    for _, row in correlations.iterrows():
        name = str(row["relationship"]).replace("<->", "frente a")
        pearson, spearman = number(row["pearson"]), number(row["spearman"])
        if name not in labels or pearson == "N/D" or spearman == "N/D":
            continue
        yield (f"{name}: Pearson {pearson} y Spearman {spearman}, "
               f"en {row['n']} casos. Los coeficientes resumen la dirección y magnitud de la asociación observada.")
