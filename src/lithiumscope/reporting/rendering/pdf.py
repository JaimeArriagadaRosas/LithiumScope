"""Render a single academic document atomically from prepared evidence."""
from __future__ import annotations

from pathlib import Path
from uuid import uuid4
from lithiumscope.core.logging.session import get_logger
from lithiumscope.reporting.context import ReportContext
from lithiumscope.reporting.document.cover import build_cover
from lithiumscope.reporting.document.contents import build_contents
from lithiumscope.reporting.document.structure import compose
from lithiumscope.reporting.document.predictive import build_predictive_document
from lithiumscope.reporting.rendering.pagination import AcademicDocument
from lithiumscope.reporting.rendering.styles import build_styles


def write_pdf_report(path: Path, context: ReportContext) -> Path:
    path.parent.mkdir(parents=True,exist_ok=True)
    logger=get_logger("reporting.pdf")
    styles=build_styles()
    temporary=path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    document=AcademicDocument(str(temporary),title=context.title,author="LithiumScope")
    raw = build_predictive_document(context, styles)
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
