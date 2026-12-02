"""Publish the winning competition presentation without changing model evidence."""
from lithiumscope.model_2.evaluation.artifacts import competition_workbook_sheets
from lithiumscope.reporting.exports.dashboard import build_dashboard
from lithiumscope.results.organization.thematic_exports import export_thematic
from lithiumscope.results.organization.candidate_diagnostics import compact_candidate_diagnostics


def publish_winner_presentation(context, ranking, results, y, baseline, winner, model_path, metadata_path, refinement_report):
    export_thematic(
        context.exports, context.tables.glob("*.csv"),
        existing=competition_workbook_sheets(ranking, results, y, baseline, context.tables), scope="training", strict=False,
    )
    compact_candidate_diagnostics(context.tables)
    (context.exports / "winner.txt").write_text(
        f"algorithm={winner}\nmodel={model_path}\nmetadata={metadata_path}\n",
        encoding="utf-8",
    )

    build_dashboard(
        context.root,
        "LithiumScope — Modelo 2 · Fine-tuning" if refinement_report is not None else "LithiumScope — Modelo 2 · Competencia",
    )
