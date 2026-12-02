from __future__ import annotations

from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Spacer

from lithiumscope.reporting.sections.cases.case_cards import (
    case_lookup,
    case_story,
)
from lithiumscope.reporting.rendering.formatting import (
    number,
)
from lithiumscope.reporting.rendering.primitives import (
    paragraph,
    table,
)


def build_cases(context, styles) -> list:
    story: list = [
        PageBreak(),
        paragraph(
            "8. Resumen de casos",
            styles["LS_H1"],
        ),
    ]

    paired = context.paired
    concordance_lookup = case_lookup(
        context.concordance
    )
    if paired.empty:
        story.append(
            paragraph(
                "No existen casos emparejados.",
                styles["LS_Body"],
            )
        )
    else:
        rows = [
            [
                "Caso",
                "Li real",
                "Li M1",
                "Error abs.",
                "Score M2",
                "Cat. desc. M2",
                "Clase op. M2",
                "Concordancia",
            ]
        ]
        for _, row in paired.iterrows():
            case_id = str(row["case_id"])
            real = row.get("Li_icpms")
            predicted = row.get("Li_icpms_predicted")
            error = row.get("report_absolute_error")
            concordance_row = (
                concordance_lookup.get(case_id)
            )
            rows.append(
                [
                    case_id,
                    number(real, 2),
                    number(predicted, 2),
                    number(error, 2),
                    number(
                        row.get(
                            "prospectivity_score"
                        ),
                        3,
                    ),
                    str(
                        row.get(
                            "priority",
                            "N/D",
                        )
                    ).upper(),
                    row.get("report_operating_class", "N/D"),
                    (
                        str(
                            concordance_row.get(
                                "concordance",
                                "N/D",
                            )
                        )
                        if concordance_row is not None
                        else "N/D"
                    ),
                ]
            )
        story.append(
            table(
                rows, title='Resultados de los casos emparejados', explanation='Se presentan los valores observados, las predicciones, sus errores y la categoría descriptiva y operativa de M2 para comparar cada caso.',
                widths=[
                    2.1 * cm,
                    1.6 * cm,
                    1.6 * cm,
                    1.6 * cm,
                    1.6 * cm,
                    2.0 * cm,
                    2.0 * cm,
                    3.5 * cm,
                ],
                font_size=6.4,
            )
        )
        if context.model_2_classification_threshold is not None:
            story.append(
                paragraph(
                    "Cat. desc. M2 usa cortes fijos del score "
                    "(BAJA < 0.40; MEDIA 0.40-0.70; "
                    "ALTA >= 0.70). Clase op. M2 usa el "
                    f"umbral operativo del modelo "
                    f"({context.model_2_classification_threshold:.3f}).",
                    styles["LS_Small"],
                )
            )

    story.extend(
        [
            PageBreak(),
            paragraph(
                "9. Interpretacion caso por caso",
                styles["LS_H1"],
            ),
        ]
    )
    model_1_lookup = case_lookup(
        context.model_1_predictions
    )
    model_2_lookup = case_lookup(
        context.model_2_predictions
    )
    concordance_lookup = case_lookup(
        context.concordance
    )
    case_ids = list(
        dict.fromkeys(
            [
                *model_1_lookup.keys(),
                *model_2_lookup.keys(),
            ]
        )
    )
    for index, case_id in enumerate(case_ids):
        story.extend(
            case_story(
                case_id=case_id,
                model_1_row=model_1_lookup.get(
                    case_id
                ),
                model_2_row=model_2_lookup.get(
                    case_id
                ),
                concordance_row=(
                    concordance_lookup.get(
                        case_id
                    )
                ),
                styles=styles,
            )
        )
        if index != len(case_ids) - 1:
            story.append(Spacer(1, 4))
    return story
