from __future__ import annotations

from reportlab.lib.units import cm
from reportlab.platypus import Image, KeepTogether, PageBreak, Spacer

from lithiumscope.reporting.rendering.primitives import paragraph


FIGURE_EXPLANATIONS = {
    "li_real_vs_model_1": (
        "La diagonal discontinua es la predicción ideal (y=x); la "
        "recta continua resume la tendencia lineal ajustada a estos casos."
    ),
    "li_real_vs_model_2_score": (
        "La recta resume la asociación lineal observada entre Li medido "
        "y score M2, mostrando la relación entre la referencia geoquímica y el ordenamiento espacial."
    ),
    "model_1_vs_model_2_score": (
        "La recta resume la tendencia entre las estimaciones geoquímicas y las puntuaciones espaciales de los casos evaluados."
    ),
    "model_1_vs_model_2_ood": (
        "La diagonal indica igual fracción fuera de dominio; "
        "las líneas punteadas marcan el corte OOD de 25 %."
    ),
    "model_1_absolute_error_by_case": (
        "Las barras son errores absolutos por caso. "
        "La línea horizontal de trazo y punto indica la media observada."
    ),
    "model_2_score_by_case": (
        "La línea de trazo y punto indica el score medio. "
        "Las líneas punteadas señalan los cortes descriptivos 0,40 y 0,70."
    ),
    "model_1_ood_by_case": (
        "La línea punteada marca el 25 % de variables fuera de rango y la de trazo y punto, la media. El gráfico caracteriza la cobertura del dominio de cada entrada."
    ),
    "model_2_ood_by_case": (
        "La línea punteada marca el 25 % de variables fuera de rango y la de trazo y punto, la media. El gráfico caracteriza la cobertura del dominio de cada entrada."
    ),
}


def build_figures(context, styles) -> list:
    story: list = [
        PageBreak(),
        paragraph("7. Graficas", styles["LS_H1"]),
    ]
    for figure in context.figures:
        if not figure.is_file() or figure.stem == "sentinel_inputs":
            continue
        image = Image(str(figure), width=16*cm, height=10*cm, kind="proportional")
        title = figure.stem.replace("_", " ").title()
        description = FIGURE_EXPLANATIONS.get(figure.stem)
        if not description:
            description = "Representaci\u00f3n del artefacto cient\u00edfico identificado por su nombre; consulte los datos de la ejecuci\u00f3n para su interpretaci\u00f3n."
        image.academic_figure = (title, description, "Elaboraci\u00f3n propia a partir de las predicciones y diagn\u00f3sticos registrados.")
        story.append(image)
    return story



PREDICTIVE_FIGURES = {
    "association": (
        ("model_1_vs_model_2_score", "Concentración estimada frente a prioridad espacial"),
        ("model_2_score_by_case", "Prioridad exploratoria por caso"),
        ("model_1_ood_by_case", "Aplicabilidad del M1 por caso"),
        ("model_2_ood_by_case", "Aplicabilidad del M2 por caso"),
    ),
    "retrospective": (
        ("li_real_vs_model_1", "Litio observado frente a estimado"),
        ("model_1_absolute_error_by_case", "Error absoluto de concentración por caso"),
        ("li_real_vs_model_2_score", "Litio observado frente a prioridad espacial"),
    ),
}


def predictive_figures(context, group):
    """Allow only plots of the actual prediction, never historical research."""
    available = {p.stem: p for p in context.figures if p.is_file()}
    for stem, title in PREDICTIVE_FIGURES[group]:
        if stem not in available:
            continue
        image = Image(str(available[stem]), width=16*cm, height=9*cm, kind="proportional")
        image.academic_figure = (title, FIGURE_EXPLANATIONS[stem],
                                 "Elaboración propia a partir de los resultados de la ejecución.")
        yield image
