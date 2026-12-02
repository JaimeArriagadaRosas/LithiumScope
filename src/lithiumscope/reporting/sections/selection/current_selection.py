"""Render the already snapshotted current-model evidence, never read training files."""
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak

from lithiumscope.reporting.rendering.primitives import paragraph, table


def _number(value):
    if value is None:
        return "N/D"
    try:
        return f"{float(value):.4f}"
    except (TypeError,ValueError):
        return str(value)


def build_current_selection(evidence,styles):
    out=[PageBreak(),paragraph("Anexo científico — modelos utilizados",styles["LS_H1"]),
         paragraph("Candidatos de desarrollo; no se certifica un release ni una validación externa independiente.",styles["LS_Body"])]
    for group,model in evidence["models"].items():
        out.append(paragraph(f"{group.upper()} — {model.get('algorithm')} | {model.get('run_id')}",styles["LS_H2"]))
        eda=model.get("eda")
        if eda:
            out.append(paragraph(f"EDA ligado al entrenamiento: {eda['run_id']}; {eda['rows_prepared']} filas, {eda['features']} variables. Integridad verificada.",styles["LS_Small"]))
        else:
            out.append(paragraph("EDA ligado a esta versión: no disponible.",styles["LS_Small"]))
        metrics=model.get("metrics",{})
        if metrics:
            out.append(table([["Métrica archivada","Valor"]]+[[k,_number(v)] for k,v in metrics.items() if isinstance(v,(int,float))], title='Indicadores archivados del candidato', explanation='Los valores corresponden al entrenamiento identificado, no a las predicciones de esta demostración.',
                             widths=[11*cm,5*cm],font_size=7.5))
        ranking=model.get("ranking",[])
        keys=("rmse_mean","mae_mean","r2_mean") if group=="model_1" else ("roc_auc_mean","average_precision_mean","brier_score_mean")
        if ranking:
            out.append(table([["Familia","Estado",*keys]]+[[r.get("label",r.get("algorithm")),r.get("status"),*[_number(r.get(k)) for k in keys]] for r in ranking], title='Competencia de alternativas', explanation='Las métricas y los estados permiten examinar las alternativas evaluadas en el mismo registro de competencia.',widths=[6*cm,2.2*cm,2.6*cm,2.6*cm,2.6*cm],font_size=7))
        treatment=model.get("winner_treatment")
        if treatment:
            data=treatment["data"]
            out.append(paragraph(f"Tratamiento ganador registrado: {treatment['file']}.",styles["LS_Small"]))
            if isinstance(data,dict):
                values=[[k,str(v)] for k,v in data.items() if isinstance(v,(str,int,float,bool))]
                if values:
                    out.append(table([["Parámetro","Valor"],*values], title='Parámetros del tratamiento elegido', explanation='Los parámetros documentan el tratamiento realmente registrado y facilitan reconstruir sus condiciones.',widths=[7*cm,9*cm],font_size=7))
        paired=evidence["paired"][group]
        if paired["state"] in {"paired_development_only","reconstructed_development_only"}:
            data=paired["data"]
            reconstructed=paired["state"]=="reconstructed_development_only"
            reference=data["reference_metrics"] if reconstructed else data["release_metrics"]
            keys=sorted(set(reference) & set(data["candidate_metrics"]))
            title=("Referencia M2 reconstruida — mismos casos, corte Li 21,6 ppm" if reconstructed
                   else "Comparación OOF emparejada exploratoria contra el release")
            out.append(paragraph(title,styles["LS_H2"]))
            out.append(table([["Métrica","Referencia" if reconstructed else "Release","Candidato"]]+[[k,_number(reference[k]),_number(data["candidate_metrics"][k])] for k in keys], title='Comparación pareada de desarrollo', explanation='La comparación conserva las condiciones y las métricas comunes, sin certificar validación independiente.',widths=[8*cm,4*cm,4*cm],font_size=7))
            if reconstructed:
                old,new=data["published_descriptive_metrics"],data["candidate_native_metrics"]
                out.append(paragraph("Release publicado y candidato — protocolos propios, comparación descriptiva.",styles["LS_Small"]))
                out.append(table([["Métrica","Release publicado","Candidato"]]+[[k,_number(old[k]),_number(new[k])] for k in ("roc_auc","average_precision","brier")], title='Indicadores de los protocolos nativos', explanation='Las métricas del candidato y del release son descriptivas cuando las condiciones de evaluación difieren.',widths=[8*cm,4*cm,4*cm],font_size=7))
            if data.get("gains"):
                out.append(table([["Ganancia positiva","Valor","IC95 inferior","IC95 superior"]]+[[r["metric"],_number(r["observed_gain"]),_number(r["ci95_group_lower"]),_number(r["ci95_group_upper"])] for r in data["gains"]], title='Ganancias e incertidumbre de la comparación', explanation='Los intervalos de confianza sitúan la ganancia observada dentro de su incertidumbre agrupada.',widths=[4*cm,4*cm,4*cm,4*cm],font_size=7))
        else:
            out.append(paragraph("Comparación OOF emparejada: no disponible para estos artefactos; no se sustituye por métricas ajenas.",styles["LS_Small"]))
    diagnostics=evidence.get("m2_diagnostics",{})
    if diagnostics.get("state")=="complete":
        data=diagnostics["data"]
        out.append(paragraph("Diagnóstico científico histórico M2",styles["LS_H2"]))
        fields=(("Muestras evaluadas","samples"),("Históricas","historical"),
                ("GEOROC provisionales","GEOROC_provisional"),
                ("QA espectral aprobado","spectral_QA_pass"),
                ("QA no aprobado, retenidas en TEST","spectral_QA_fail_but_test_retained"),
                ("Proxy óptico SCL aceptado","SCL_accepted_as_optical_proxy"),
                ("Abstenciones SCL","SCL_abstentions"),
                ("Sitios con etiquetas contradictorias","historical_conflicting_label_sites"),
                ("OOD superior al 25 %","OOD_above_25pct"),
                ("Escenas de la cohorte","STAC_scenes"),
                ("Escenas del inventario original de 783","STAC_source_inventory_scenes_783"))
        out.append(table([["Indicador","Valor"]]+[[label,str(data.get(key,"N/D"))] for label,key in fields], title='Diagnósticos científicos del Modelo 2', explanation='Las condiciones espectrales, de identidad y de calidad explican las limitaciones de la cohorte histórica.',
                         widths=[12*cm,4*cm],font_size=7))
        out.append(paragraph("Proxy óptico SCL, no certificación de roca en terreno. Evidencia de desarrollo, no validación externa independiente.",styles["LS_Small"]))
    elif diagnostics:
        out.append(paragraph("Diagnóstico científico histórico M2: no disponible para el modelo utilizado.",styles["LS_Small"]))
    oasis=evidence.get("oasis_m1")
    if oasis:
        out.append(paragraph("Referencia académica OASIS (M1)",styles["LS_H2"]))
        out.append(table([["Muestras","RMSE medio","R² medio"],[str(oasis["rows"]),_number(oasis["rmse_mean"]),_number(oasis["r2_mean"])]], title='Referencia académica OASIS', explanation='Los indicadores del trabajo académico son una referencia descriptiva; no equivalen a una comparación sobre los mismos casos.',widths=[4*cm,6*cm,6*cm],font_size=7.5))
        out.append(paragraph("Alarc\u00f3n Arias y Saud Rauld (2026). "+oasis["protocol"]+" Comparación descriptiva: no son los mismos datos ni folds.",styles["LS_Small"]))
    academic=evidence.get("m1_academic")
    if academic:
        out.append(paragraph("Piloto académico propio (M1)",styles["LS_H2"]))
        out.append(table([["Muestras","Trials/fold","RMSE medio","R² medio"],[str(academic["rows"]),str(academic["trials_per_outer_fold"]),_number(academic["rmse_mean"]),_number(academic["r2_mean"])]], title='Evaluación del piloto académico propio', explanation='La población y el protocolo documentan las condiciones del piloto y restringen la interpretación de sus métricas.',widths=[4*cm,4*cm,4*cm,4*cm],font_size=7))
        out.append(paragraph("Cohorte recortada propia; validación aleatoria anidada, no espacial.",styles["LS_Small"]))
    for key,title in (("m1_targeted","Refinamiento focalizado M1"),("m1_balanced","Balanceo y expertos M1")):
        result=evidence.get(key)
        if not result:
            continue
        out.append(paragraph(title+" — investigación de desarrollo",styles["LS_H2"]))
        out.append(paragraph(f"{result['configurations']} configuraciones; {result['attempted_evaluations']} evaluaciones y {result['calibration_fits']} ajustes de calibración y {result.get('extra_regime_fits',0)} ajustes adicionales por régimen. No se guardaron modelos nuevos.",styles["LS_Body"]))
        out.append(table([["Familia","Política","RMSE global","MAE global","R² global"]]+[[r["algorithm"],r["policy"],_number(r.get("global_rmse")),_number(r.get("global_mae")),_number(r.get("global_r2"))] for r in result["summary"]], title='Resultados de las políticas de refinamiento', explanation='Los errores de las alternativas permiten comparar los tratamientos de desarrollo bajo las condiciones registradas.',widths=[4.3*cm,4.3*cm,2.5*cm,2.5*cm,2.4*cm],font_size=7))
    research=evidence.get("research_sources",[])
    if research:
        out.append(paragraph("Fuentes de investigación — no incorporadas al entrenamiento",styles["LS_H2"]))
        out.append(table([["Fuente","Filas candidatas","QC sin alerta de identidad","Li >696 ppm","Aprobadas"]]+[
            [row["source"],str(row["summary"].get("candidate_rows")),str(row["summary"].get("qc_no_identity_flag_rows")),
             str(row["summary"].get("above_696_qc_no_identity_flag")),str(row["summary"].get("approved_rows"))] for row in research], title='Cribado de fuentes candidatas', explanation='Los recuentos describen la revisión de posibles datos; no acreditan que hayan sido incorporados al entrenamiento.',
             widths=[5*cm,2.5*cm,3.5*cm,2.5*cm,2.5*cm],font_size=7))
        out.append(paragraph("El cribado descriptivo no prueba independencia ni autoriza incorporación de muestras.",styles["LS_Small"]))
    return out
