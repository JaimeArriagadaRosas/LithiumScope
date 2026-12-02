"""Verify logical tables after restoring their physical archive members."""
import json
from pathlib import Path

from lithiumscope.results.packaging.cache_policy import safe_path


def verify_catalogs(root, entries):
    from lithiumscope.results.organization.eda_tables import CATALOG, verify_catalog
    restored_tables = 0
    from lithiumscope.results.organization.sealed_reports import CATALOG as REPORT_CATALOG, verify_report_catalog
    reports_verified = 0
    from lithiumscope.results.organization.candidate_diagnostics import CATALOG as CANDIDATE_CATALOG, verify_candidate_diagnostics
    candidates_verified = 0
    from .preparation_views import CATALOG as PREPARATION_CATALOG, restore_preparation_review
    preparation_verified = 0
    for row in entries:
        if Path(row["source_path"]).name == CATALOG:
            directory = safe_path(root, row["source_path"]).parent
            logical, _ = verify_catalog(directory)
            restored_tables += len(logical)
        elif Path(row["source_path"]).name == REPORT_CATALOG:
            directory = safe_path(root, row["source_path"]).parent
            manifest = json.loads((directory / "manifest.json").read_bytes())
            if manifest.get("table_catalog_sha256", row["original_sha256"]) != row["original_sha256"]:
                raise ValueError("Original report catalog identity differs")
            reports_verified += len(verify_report_catalog(directory, manifest["outputs"])["tables"])
        elif Path(row["source_path"]).name == CANDIDATE_CATALOG:
            directory = safe_path(root, row["source_path"]).parent
            candidates_verified += len(verify_candidate_diagnostics(directory)["tables"])
        elif Path(row["source_path"]).name == PREPARATION_CATALOG:
            directory = safe_path(root, row["source_path"]).parent
            preparation_verified += len(restore_preparation_review(directory))
    return {"descriptive_tables_verified": restored_tables, "report_tables_verified": reports_verified,
            "candidate_tables_verified": candidates_verified, "preparation_tables_verified": preparation_verified}
