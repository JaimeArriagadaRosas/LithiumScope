"""Resolve compacted logical table identities to verified physical dependencies."""
import json
from pathlib import Path

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.organization.eda_tables import verify_catalog
from lithiumscope.results.organization.candidate_diagnostics import BOOK, CATALOG, verify_candidate_diagnostics
from lithiumscope.results.organization.sealed_reports import verify_report_catalog
from lithiumscope.results.packaging.cache_policy import safe_path


def compacted_links(root, index):
    root = Path(root).resolve()
    aliases, issues = {}, []
    for name, item in sorted(index.items()):
        if Path(name).name not in {"table_catalog.json", "report_tables.json", CATALOG}:
            continue
        try:
            path = safe_path(root, name)
            if item["hash_state"] != "verified" or file_sha256(path) != item["sha256"]:
                raise ValueError("Unverified catalog")
            folder = path.parent
            if path.name == CATALOG:
                data = verify_candidate_diagnostics(folder)
                tables = {key: {**record, "workbook": BOOK} for key, record in data["tables"].items()}
                books = {BOOK: data["workbook_sha256"]}
            elif path.name == "report_tables.json":
                data = verify_report_catalog(folder)
                tables, books = data["tables"], data["workbooks"]
            else:
                tables, books = verify_catalog(folder)
                manifest = json.loads(safe_path(folder, "manifest.json").read_bytes())
                outputs = manifest["artifacts"]
                for logical, record in tables.items():
                    if logical in outputs:
                        if outputs[logical] != record["sha256"]:
                            raise ValueError("EDA logical hash differs")
                    elif (outputs.get(path.name) != item["sha256"]
                          or outputs.get(record["workbook"]) != books[record["workbook"]]):
                        raise ValueError("Unsealed EDA catalog")
            pending = {}
            for logical, record in tables.items():
                source = safe_path(folder, logical).relative_to(root).as_posix()
                book = safe_path(folder, record["workbook"]).relative_to(root).as_posix()
                if source in index or source in aliases or source in pending:
                    raise ValueError("Ambiguous compacted table")
                digest = books[record["workbook"]]
                if book not in index or index[book]["hash_state"] != "verified" or index[book]["sha256"] != digest:
                    raise ValueError("Compacted workbook absent from verified inventory")
                pending[source] = (record["sha256"], ((book, digest), (name, item["sha256"])))
            aliases.update(pending)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            issues.append({"path": name, "reason": "compacted_catalog_" + type(exc).__name__})
    return aliases, issues
