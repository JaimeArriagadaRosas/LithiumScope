"""Standalone cover, without a heading in the table of contents."""
from reportlab.platypus import Spacer, PageBreak
from reportlab.lib.units import cm
from lithiumscope.reporting.rendering.primitives import paragraph


def build_cover(context, styles):
    return [
        Spacer(1, 6 * cm),
        paragraph(context.title, styles["LS_Title"]),
        Spacer(1, 18),
        paragraph("Informe científico de predicción integrada", styles["LS_Subtitle"]),
        Spacer(1, 18),
        paragraph(f"Ejecución: {context.run_id}", styles["LS_Subtitle"]),
        paragraph(f"Modo: {context.mode}", styles["LS_Subtitle"]),
        PageBreak(),
    ]
