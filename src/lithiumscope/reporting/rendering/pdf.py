"""Render a single academic document atomically from prepared evidence."""
from __future__ import annotations

from pathlib import Path
from uuid import uuid4
from lithiumscope.core.logging.session import get_logger
from lithiumscope.reporting.context import ReportContext
from lithiumscope.reporting.document.cover import build_cover
from lithiumscope.reporting.document.contents import build_contents
from lithiumscope.reporting.document.references import build_references
from lithiumscope.reporting.document.structure import compose, flattened, primary_groups, subsections
from reportlab.platypus import Image
from lithiumscope.reporting.sections.cases.cases import build_cases
from lithiumscope.reporting.sections.figures import build_figures
from lithiumscope.reporting.sections.decision import build_decision_page
from lithiumscope.reporting.sections.notes import build_notes
from lithiumscope.reporting.sections.selection.model_selection import build_model_selection
from lithiumscope.reporting.sections.overview import build_overview
from lithiumscope.reporting.sections.performance import build_performance
from lithiumscope.reporting.sections.spatial import build_spatial
from lithiumscope.reporting.rendering.pagination import AcademicDocument
from lithiumscope.reporting.rendering.primitives import paragraph
from lithiumscope.reporting.rendering.styles import build_styles


def write_pdf_report(path: Path, context: ReportContext) -> Path:
    path.parent.mkdir(parents=True,exist_ok=True)
    logger=get_logger("reporting.pdf")
    styles=build_styles()
    temporary=path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    document=AcademicDocument(str(temporary),title=context.title,author="LithiumScope")
    raw=[paragraph("Introducción",styles["LS_H1"]),
         paragraph("Este informe analiza las predicciones geoquímicas y espaciales obtenidas "
                   "por LithiumScope. La finalidad es describir las salidas, su trazabilidad, "
                   "la aplicabilidad y el alcance de las comparaciones, sin confundir "
                   "la prioridad exploratoria con una confirmación de yacimientos.",styles["LS_Body"])]
    source=(context.input_info or {}).get("demonstration",{})
    if source.get("source_repository")=="siwill22/andes_paleoelevation":
        raw.append(paragraph("Los casos versionados proceden del repositorio de datos andes paleoelevation (siwill22, s. f.).", styles["LS_Body"]))
    if context.mode=="demonstration" or context.model_2_identity.get("bands"):
        raw.append(paragraph("La evidencia multibanda se obtiene de la misi\u00f3n Sentinel-2 (European Space Agency, s. f.).",styles["LS_Body"]))
    def heading(title):
        return paragraph(title, styles["LS_H1"])

    raw.append(heading("Metodolog\u00eda de predicci\u00f3n integrada"))
    raw.extend(subsections(build_overview(context, styles), styles))
    performance = primary_groups(build_performance(context, styles))
    if len(performance) < 3:
        raise ValueError("Missing model performance sections")
    figure_groups = {"m1": [], "m2": [], "integrated": [], "annex": []}
    for figure in flattened(build_figures(context, styles)):
        if not isinstance(figure, Image):
            continue
        stem = Path(figure.filename).stem
        if stem in {"li_real_vs_model_1", "model_1_absolute_error_by_case", "model_1_ood_by_case"}:
            group = "m1"
        elif stem in {"li_real_vs_model_2_score", "model_2_score_by_case", "model_2_ood_by_case"}:
            group = "m2"
        elif stem in {"model_1_vs_model_2_score", "model_1_vs_model_2_ood"}:
            group = "integrated"
        else:
            group = "annex"
        figure_groups[group].append(figure)
    raw.extend(performance[0] + figure_groups["m1"])
    raw.extend(performance[1] + figure_groups["m2"])
    raw.append(heading("An\u00e1lisis espacial"))
    raw.extend(subsections(build_spatial(context, styles), styles))
    raw.append(heading("Evaluaci\u00f3n y concordancia integrada"))
    for group in performance[2:]:
        raw.extend(subsections(group, styles))
    raw.extend(figure_groups["integrated"])
    raw.append(heading("Priorizaci\u00f3n de casos"))
    raw.extend(subsections(build_decision_page(context, styles), styles))
    raw.append(heading("Conclusiones y limitaciones"))
    raw.extend(subsections(build_notes(context, styles), styles))
    raw.append(heading("Anexos"))
    raw.extend(subsections(build_model_selection(context, styles), styles))
    raw.extend(subsections(build_cases(context, styles), styles))
    if figure_groups["annex"]:
        raw.append(paragraph("Evidencia gr\u00e1fica complementaria", styles["LS_H2"]))
        raw.extend(figure_groups["annex"])
    raw.extend(build_references(context, styles))
    story=build_cover(context,styles)+build_contents(styles)+compose(raw,styles)
    try:
        document.multiBuild(story)
        temporary.replace(path)
        logger.info("PDF generated run=%s path=%s",context.run_id,path)
    except Exception:
        logger.exception("PDF generation failed run=%s",context.run_id)
        raise
    finally:
        temporary.unlink(missing_ok=True)
    return path
