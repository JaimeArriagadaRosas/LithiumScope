"""Composition policy for the integrated predictive deliverable."""
from lithiumscope.reporting.document.references import build_references
from lithiumscope.reporting.rendering.primitives import paragraph
from lithiumscope.reporting.sections.opening import build_opening
from lithiumscope.reporting.sections.decision import build_decision_page, build_decision_details, retrospective_paragraph
from lithiumscope.reporting.sections.spatial import build_spatial
from lithiumscope.reporting.sections.figures import predictive_figures
from lithiumscope.reporting.sections.integrated_summary import retrospective_metrics, predictive_associations
from lithiumscope.reporting.sections.cases.predictive_cards import build_predictive_cases
from lithiumscope.reporting.sections.predictive_notes import build_predictive_notes


def build_predictive_document(context, styles):
    """Use only inference evidence; training reports retain their own builders."""
    raw = build_opening(context, styles)
    raw.extend(build_decision_page(context, styles, summary=True))
    raw.extend(build_decision_details(context, styles, include_retrospective=False))
    raw.extend(build_spatial(context, styles, include_preview=False, predictive=True))
    raw.extend([
        paragraph("Concordancia y divergencias", styles["LS_H2"]),
        paragraph("Las estimaciones de concentración y las puntuaciones de prioridad describen evidencias distintas. Las gráficas comparan únicamente los casos de esta ejecución; una discrepancia no implica por sí sola un error.", styles["LS_Body"]),
    ])
    raw.extend(paragraph(text, styles["LS_Body"]) for text in predictive_associations(context))
    raw.extend(predictive_figures(context, "association"))
    raw.append(paragraph("Comprobación retrospectiva", styles["LS_H2"]))
    raw.extend(paragraph(text, styles["LS_Body"]) for text in retrospective_metrics(context))
    if context.decision.retrospective:
        raw.append(retrospective_paragraph(context.decision, styles))
    raw.extend(predictive_figures(context, "retrospective"))
    raw.extend(build_predictive_cases(context, styles))
    raw.extend(build_predictive_notes(context, styles))
    raw.extend(build_references(context, styles))
    return raw
