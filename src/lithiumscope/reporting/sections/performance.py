from __future__ import annotations

from reportlab.lib.units import cm
from reportlab.platypus import PageBreak

from lithiumscope.reporting.rendering.formatting import number
from lithiumscope.reporting.sections.performance_concordance import performance_concordance
from lithiumscope.reporting.rendering.primitives import (
    paragraph,
    table,
)


def _metric_rows(metrics: dict) -> list[list]:
    if not metrics:
        return [
            ["Metrica", "Valor"],
            ["Sin metricas disponibles", "N/D"],
        ]
    return [["Metrica", "Valor"]] + [
        [key, number(value, 4)]
        for key, value in metrics.items()
    ]


def build_performance(context, styles) -> list:
    story: list = [
        PageBreak(),
        paragraph(
            "Resultados del Modelo 1",
            styles["LS_H1"],
        ),
        table(
            _metric_rows(context.model_1_metrics), title='Indicadores de evaluación del Modelo 1', explanation='RMSE y MAE expresan los errores de concentración; el resto de los indicadores describe la evaluación de los casos disponibles.',
            widths=[8.0 * cm, 7.0 * cm],
            font_size=8.5,
        ),
        paragraph(
            "Resultados del Modelo 2",
            styles["LS_H1"],
        ),
        table(
            _metric_rows(context.model_2_metrics), title='Indicadores de evaluación del Modelo 2', explanation='Los indicadores de ordenamiento y de clasificación describen aspectos diferentes de la prospectividad y dependen del alcance de la evaluación.',
            widths=[8.0 * cm, 7.0 * cm],
            font_size=8.5,
        ),
        paragraph(
            "Como leer estas metricas",
            styles["LS_H2"],
        ),
        paragraph(
            "Modelo 1: RMSE penaliza mas los errores grandes; MAE "
            "resume el error absoluto medio; R2 compara la varianza "
            "explicada frente a una referencia constante. El Li real "
            "se usa aqui solo como ground truth para evaluacion "
            "externa.",
            styles["LS_Small"],
        ),
        paragraph(
            "Modelo 2: ROC-AUC y Average Precision describen "
            "capacidad de ordenamiento. Balanced Accuracy, precision, "
            "recall y F1 dependen del umbral operativo. El score "
            "representa prioridad exploratoria relativa: no es "
            "concentracion de Li ni probabilidad de yacimiento.",
            styles["LS_Small"],
        ),
    ]

    threshold = context.model_2_classification_threshold
    if threshold is not None:
        positive_count = context.statistics["positive_count"]
        score_count = context.statistics["score_count"]
        story.append(
            paragraph(
                f"Con el umbral operativo actual "
                f"({threshold:.3f}), Modelo 2 clasifico "
                f"{positive_count}/{score_count} casos como "
                "positivos.",
                styles["LS_Small"],
            )
        )

    story.extend(
        [
            PageBreak(),
            paragraph(
                "5. Validacion de entrenamiento vs. evaluacion actual",
                styles["LS_H1"],
            ),
            paragraph(
                "El delta se calcula como evaluacion externa menos "
                "CV/OOF de entrenamiento. Debe interpretarse junto con "
                "tamaño muestral, dominio y aplicabilidad; por si "
                "solo no establece la causa de una diferencia de "
                "rendimiento.",
                styles["LS_Small"],
            ),
        ]
    )

    comparison = context.training_vs_external
    if comparison.empty:
        story.append(
            paragraph(
                "Sin comparacion disponible.",
                styles["LS_Body"],
            )
        )
    else:
        rows = [
            [
                "Modelo",
                "Metrica",
                "CV/OOF de entrenamiento",
                "Externo",
                "Delta",
            ]
        ]
        for _, row in comparison.iterrows():
            rows.append(
                [
                    row.get("model_group"),
                    row.get("metric"),
                    number(
                        row.get("training_oof"),
                        4,
                    ),
                    number(
                        row.get("external_demo"),
                        4,
                    ),
                    number(
                        row.get(
                            "delta_external_minus_training"
                        ),
                        4,
                    ),
                ]
            )
        story.append(
            table(
                rows, title='Comparación de evaluación actual y entrenamiento', explanation='El delta distingue los resultados del conjunto evaluado de los indicadores de entrenamiento; la comparabilidad depende del protocolo y de las poblaciones.',
                widths=[
                    2.5 * cm,
                    3.0 * cm,
                    3.5 * cm,
                    3.5 * cm,
                    3.5 * cm,
                ],
                font_size=7.5,
            )
        )

    story.extend(performance_concordance(context, styles))
    return story
