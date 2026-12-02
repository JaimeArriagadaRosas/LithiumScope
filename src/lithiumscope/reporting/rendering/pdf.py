"""Render a single academic document atomically from prepared evidence."""
from __future__ import annotations

from pathlib import Path
from uuid import uuid4
from lithiumscope.core.logging.session import get_logger
from lithiumscope.reporting.context import ReportContext
from lithiumscope.reporting.document.cover import build_cover
from lithiumscope.reporting.document.contents import build_contents
from lithiumscope.reporting.document.references import build_references
from lithiumscope.reporting.document.structure import compose, subsections
from lithiumscope.reporting.sections.opening import build_opening
from lithiumscope.reporting.sections.cases.cases import build_cases
from lithiumscope.reporting.sections.figures import build_figures
from lithiumscope.reporting.sections.decision import build_decision_page, build_decision_details
from lithiumscope.reporting.sections.notes import build_notes
from lithiumscope.reporting.sections.selection.model_selection import build_model_selection
from lithiumscope.reporting.sections.overview import build_overview
from lithiumscope.reporting.sections.performance import build_performance
from lithiumscope.reporting.sections.spatial import build_spatial
from lithiumscope.reporting.rendering.pagination import AcademicDocument
from lithiumscope.reporting.rendering.styles import build_styles
from lithiumscope.reporting.rendering.primitives import paragraph


def write_pdf_report(path: Path, context: ReportContext) -> Path:
    path.parent.mkdir(parents=True,exist_ok=True)
    logger=get_logger("reporting.pdf")
    styles=build_styles()
    temporary=path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    document=AcademicDocument(str(temporary),title=context.title,author="LithiumScope")
    raw = build_opening(context, styles)
    raw.extend(build_decision_page(context, styles, summary=True))
    raw.extend(build_decision_details(context, styles))
    raw.extend(build_spatial(context, styles, include_preview=False))
    # Group related traceability and provenance without changing their order.
    raw.append(paragraph("Trazabilidad y procedencia", styles["LS_H1"]))
    raw.extend(subsections(build_overview(context, styles), styles))
    raw.extend(build_performance(context, styles))
    raw.append(paragraph("Anexos", styles["LS_H1"]))
    raw.extend(subsections(build_model_selection(context, styles), styles))
    raw.extend(subsections(build_figures(context, styles), styles))
    raw.extend(subsections(build_cases(context, styles), styles))
    raw.extend(build_notes(context, styles))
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
