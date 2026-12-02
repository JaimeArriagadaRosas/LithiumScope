from __future__ import annotations

from reportlab.lib.units import cm
from reportlab.platypus import Image, KeepTogether, PageBreak, Spacer

from lithiumscope.reporting.rendering.primitives import paragraph
from lithiumscope.reporting.sections.integrated_summary import interpretation_paragraphs, predictive_paragraphs


def build_spatial(context, styles, *, include_preview=True, predictive=False) -> list:
    story: list = [
        Spacer(1, 0.8 * cm),
        paragraph(
            context.title,
            styles["LS_Title"],
        ),
        paragraph(
            f"Ejecucion: {context.run_id}\n"
            f"Modo: {context.mode}\n"
            "Informe generado automaticamente a partir de "
            "artefactos reproducibles.",
            styles["LS_Subtitle"],
        ),
        paragraph(
            "Análisis espacial y predictivo" if predictive else "1. Resultado espacial e interpretacion general",
            styles["LS_H1"],
        ),
    ]

    story.append(
        paragraph(
            "Interpretación científica integrada",
            styles["LS_H2"],
        )
    )

    satellite_preview = next(
        (
            path
            for path in context.figures
            if path.stem == "sentinel_inputs"
            and path.is_file()
        ),
        None,
    )
    if include_preview and satellite_preview is not None:
        image = Image(str(satellite_preview), width=15.8*cm, height=13.2*cm, kind="proportional")
        image.academic_figure = ("Parches satelitales de los casos",
            "Cada recuadro corresponde a un caso; el modelo opera sobre el parche multibanda completo, no solo sobre la vista RGB.",
            "Elaboraci\u00f3n propia a partir de las im\u00e1genes Sentinel-2 de la ejecuci\u00f3n.")
        story.append(image)

    for text in (predictive_paragraphs(context) if predictive else interpretation_paragraphs(context)):
        story.append(paragraph(text, styles["LS_Body"]))

    if not context.maps:
        return story

    if predictive:
        story.append(paragraph("Distribuci\u00f3n espacial", styles["LS_H2"]))
        story.append(paragraph("Los mapas sit\u00faan las muestras y permiten comparar la distribuci\u00f3n de las dos salidas en el espacio.", styles["LS_Body"]))

    labels = {
        "sample_locations": (
            "Mapa de muestras",
            "Ubicacion de los casos evaluados. Cuando existe Li real, "
            "el color representa su concentracion en ppm.",
        ),
        "model_results_map": (
            "Mapa de resultados de los modelos",
            "Comparacion espacial entre la concentracion estimada por "
            "Modelo 1 y el score de prioridad entregado por Modelo 2.",
        ),
    }

    for path in context.maps:
        if not path.is_file():
            continue
        title, description = labels.get(
            path.stem,
            (
                path.stem.replace("_", " ").title(),
                "",
            ),
        )
        image = Image(str(path), width=16*cm, height=10.2*cm, kind="proportional")
        image.academic_figure = (title, description or "Mapa generado a partir de las coordenadas y resultados registrados.",
                                "Elaboraci\u00f3n propia a partir de las coordenadas y predicciones de la ejecuci\u00f3n.")
        story.append(image)

    return story
