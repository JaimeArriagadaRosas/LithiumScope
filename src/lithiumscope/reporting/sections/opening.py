"""Opening pages for the actual cases and the integrated decision."""
from reportlab.lib.units import cm
from reportlab.platypus import Image

from lithiumscope.reporting.rendering.primitives import paragraph, table


def build_opening(context, styles):
    paired = context.paired
    count = len(paired)
    source = (getattr(context, "input_info", None) or {}).get("demonstration", {})
    text = f"Esta evaluación reúne {count} casos emparejados"
    if source.get("source_repository") == "siwill22/andes_paleoelevation":
        text += " procedentes del repositorio Andes paleoelevation (siwill22, s. f.)"
    text += (". El Modelo 1 estima la concentración de litio mediante datos geoquímicos, "
             "mientras que el Modelo 2 analiza la evidencia espectral y, cuando corresponde, geográfica")
    if context.mode == "demonstration" or getattr(context, "model_2_identity", {}).get("bands"):
        text += " a partir de imágenes Sentinel-2 (European Space Agency, s. f.)"
    text += ". Ambas salidas se interpretan conjuntamente después de la inferencia, sin intercambiar predicciones entre modelos."
    story = [
        paragraph("Casos de evaluación y contexto espacial", styles["LS_H1"]),
        paragraph(text, styles["LS_Body"]),
    ]
    preview = next((p for p in context.figures if p.stem == "sentinel_inputs" and p.is_file()), None)
    if preview is not None:
        image = Image(str(preview), width=16.8*cm, height=14.4*cm, kind="proportional")
        image.academic_figure = (
            "Parches satelitales de los casos evaluados",
            "Cada recuadro identifica una entrada disponible. La vista RGB ayuda a reconocer "
            "el entorno espacial, pero no reproduce todas las bandas ni los descriptores utilizados "
            "por el modelo. La ausencia de un parche no equivale a un valor de prospectividad bajo.",
            "Elaboración propia a partir de las imágenes Sentinel-2 de la ejecución.",
        )
        story.append(image)
    else:
        ids = paired["case_id"].astype(str).tolist() if "case_id" in paired else []
        if ids:
            rows = [["Caso", "Caso"]]
            rows.extend([ids[i], ids[i+1] if i+1<len(ids) else ""] for i in range(0,len(ids),2))
            story.append(table(rows, widths=[8*cm,8*cm], title="Identidades de los casos evaluados",
                               explanation="No se dispone de una vista RGB conjunta; se conservan las identidades sin inventar imágenes."))
        else:
            story.append(paragraph("No hay casos emparejados ni una vista satelital disponible.",styles["LS_Body"]))
    story.append(paragraph(
        "La evaluación permite estudiar la concordancia y las diferencias entre las dos salidas. "
        "La prioridad exploratoria que se presenta a continuación no acredita por sí sola un yacimiento "
        "ni sustituye la comprobación geológica y de laboratorio.", styles["LS_Body"]))
    return story
