"""Temporary option 5.4: shareable development report, without uploading anything."""
from __future__ import annotations

from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
import json
import logging
import math
from pathlib import Path
import platform
import sys

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.results.organization.layout import diagnostic_result_root
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.tools.inspection.development.inventory import (
    active_models, directory_record, file_record, git_identity, latest_test_report, local_path,
)

LOGGER = logging.getLogger("lithiumscope.development_snapshot")
PACKAGES = ("lithiumscope", "numpy", "pandas", "scikit-learn", "scipy", "joblib",
            "catboost", "xgboost", "optuna", "torch", "pytorch-tabnet", "rasterio",
            "pystac-client", "psutil", "pytest", "pytest-cov", "ruff", "reportlab",
            "pypdf", "PyMuPDF", "openpyxl", "matplotlib")
ARTIFACTS = (
    "data/processed/model_1/training_combined.csv",
    "data/processed/model_1/source_merge_audit.json",
    "data/interim/model_1/georoc_harmonized.csv",
    "data/processed/model_2/training_manifest.csv",
    "data/processed/model_2/relocation.json",
    "data/processed/model_2/sentinel_features.csv",
    "data/processed/model_2/sentinel_features.csv.meta.json",
    "config/model_2_frozen_spatial_folds_706.json",
    "results/model_2/experiments/representation/sentinel_methodology/inventory/local_patch_inventory_783.csv",
    "results/model_2/experiments/representation/rededge_v4/cohort_706/training_v4_170.csv",
    "results/model_2/experiments/representation/rededge_v4/cohort_706/build_status.json",
    "results/model_2/experiments/representation/rededge_v4/cohort_706/rededge_quality.csv",
    "examples/integrated_demo/cases.csv",
)
DIAGNOSTICS = (
    "results/model_1/diagnostics/data_quality/source_reconciliation",
    "results/model_1/diagnostics/preprocessing",
    "results/model_1/diagnostics/performance/high_lithium",
    "results/model_1/diagnostics/performance/baselines",
    "results/model_1/diagnostics/performance/extreme_errors",
    "results/model_1/diagnostics/data_quality/extreme_provenance",
    "results/model_1/diagnostics/spatial_validation",
    "results/model_1/eda/coordinate_lineage",
    "results/model_2/diagnostics/representation/physical_features",
    "results/model_2/diagnostics/inference/parity",
    "results/model_2/diagnostics/training/competition",
    "results/model_2/diagnostics/training/checkpoints",
    "results/diagnostics/training/optuna",
    "results/diagnostics/training/learning_curves/historical",
    "results/diagnostics/training/learning_curves/preflight",
    "results/diagnostics/resources/benchmark",
    "results/diagnostics/inference/historical_parity",
)


def _json_value(value, undefined):
    """Normalize scientific scalars without misrepresenting undefined metrics as zero."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            undefined[0] += 1
            return None
        return value
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise TypeError("Evidence mapping keys must be strings")
        return {key: _json_value(item, undefined) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item, undefined) for item in value]
    if type(value).__module__.startswith("numpy") and getattr(value, "ndim", None) == 0:
        return _json_value(value.item(), undefined)
    if type(value).__name__ == "NAType" and type(value).__module__.startswith("pandas"):
        undefined[0] += 1
        return None
    raise TypeError("Unsupported evidence value")


def _section(name, action):
    print(f"  Verificando {name}...", flush=True)
    try:
        undefined = [0]
        value = _json_value(action(), undefined)
        if not isinstance(value, dict):
            raise TypeError("Evidence section must be a mapping")
        value.setdefault("state", "OK")
        if undefined[0]:
            value["undefined_numeric_values"] = undefined[0]
    except Exception as exc:
        # Keep detailed exception in local session log, never in shared JSON.
        LOGGER.exception("Development evidence failed: %s", name)
        value = {"state": "ERROR", "error_type": type(exc).__name__,
                 "detail": "See local session log; no repair attempted"}
    print(f"  {name}: {value.get('state', 'OK')}", flush=True)
    return value


def _environment():
    packages = {}
    for name in PACKAGES:
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    return {"state": "OK", "python": platform.python_version(), "system": platform.system(),
            "system_release": platform.release(), "machine": platform.machine(),
            "virtualenv_active": sys.prefix != getattr(sys, "base_prefix", sys.prefix),
            "packages": packages}


def _resources():
    from lithiumscope.resources.manager import resource_snapshot
    return {"state": "OK", **resource_snapshot()}


def _architecture(root):
    from lithiumscope.tools.inspection.health import architecture_audit
    data = architecture_audit(root)
    from lithiumscope.tools.inspection.dependencies import audit_imports
    imports = audit_imports(root)
    unresolved = any(imports[key] for key in ("eager_cycles", "cross_model_edges",
                    "core_to_model_edges", "reporting_to_science_edges", "syntax_errors","unresolved_local_imports","retired_external_references"))
    return {"state": "WARNING" if data["files_over_300"] or data["directories_over_20"] or unresolved else "OK",
            **data, "imports": imports}


def _implementation(root):
    """Inventory criterion/test associations without treating them as acceptance."""
    from collections import Counter
    path = local_path(root, "tests/catalogs/criterion-tests.json")
    criteria = json.loads(path.read_text(encoding="utf-8"))["criteria"]
    expected = {"M1": 27, "M2": 30, "ARQ": 109}
    counts = Counter(key.split("-", 1)[0] for key in criteria)
    if counts != expected or any(not isinstance(items, list) or not items for items in criteria.values()):
        raise ValueError("Criterion association catalog is incomplete")
    missing = sorted({item for items in criteria.values() for item in items
                      if not local_path(root, item).is_file()})
    groups = {group: {"total": count, "associated": count} for group, count in counts.items()}
    return {"state": "WARNING" if missing else "OK", "groups": groups,
            "missing_test_paths": missing, "source": file_record(root, path),
            "scope": "criterion/test associations; not functional acceptance"}


def _inventory(root):
    files = [file_record(root, path) for path in ARTIFACTS]
    from lithiumscope.core.configuration.layout import CONFIG_SECTIONS
    configs = [file_record(root, f"config/{name}") for name in CONFIG_SECTIONS]
    dirs = [directory_record(root, name) for name in DIAGNOSTICS]
    dirs += [directory_record(root, name) for name in (
        "models/model_1/trained", "models/model_2/trained", "results/model_1/runs",
        "results/model_2/runs", "results/model_1/predictions", "results/model_2/predictions", "data/raw/model_2/sentinel2/patches",
        "results/model_2/experiments/representation/rededge_v4/patches",
        "results/model_2/experiments/representation/sentinel_methodology/inventory/stac_item_cache",
    )]
    return {"state": "WARNING" if any(r["state"] != "OK" for r in files+configs+dirs) else "OK",
            "files": files, "configs": configs, "directories": dirs}


def _document_evidence(root):
    from lithiumscope.results.evidence import latest_document
    from lithiumscope.tools.inspection.pdf_integrity import inspect_pdf

    results = {}
    for extension in (".pdf", ".xlsx"):
        path = latest_document(root / "results", extension)
        key = extension.lstrip(".")
        if path is None:
            results[key] = {"state": "MISSING"}
            continue
        record = file_record(root, path)
        if extension == ".pdf":
            record["structure"] = inspect_pdf(path)
        results[key] = record
    full = (results["pdf"].get("structure", {}).get("state") == "VERIFIED_STRUCTURE"
            and results["xlsx"]["state"] == "OK")
    return {"state": "OK" if full else "WARNING", "documents": results,
            "visual_review": False, "rebuilt_documents": False}


def collect_snapshot(root: Path = PROJECT_ROOT, *, validation=None) -> dict:
    from lithiumscope.tools.inspection.development.scientific import inspect_m1, inspect_m2
    root = root.resolve()
    # These scientific helpers use the application's configured workspace.
    if root != PROJECT_ROOT.resolve():
        raise ValueError("Development snapshot must use the current application workspace")
    git = _section("Git", lambda: git_identity(root))
    sections = {
        "git": git,
        "environment": _section("Entorno", _environment),
        "resources": _section("Recursos", _resources),
        "architecture": _section("Arquitectura", lambda: _architecture(root)),
        "implementation": _section("Asociaciones de criterios y pruebas", lambda: _implementation(root)),
        "inventory": _section("Inventario de artefactos", lambda: _inventory(root)),
        "models": _section("Modelos activos", lambda: active_models(root)),
        "documents": _section("Integridad documental", lambda: _document_evidence(root)),
        "tests": _section("Ultima regresion", lambda: latest_test_report(root, git.get("commit"))),
        "model_1": _section("Preflight M1", lambda: inspect_m1(root)),
        "model_2": _section("Preflight M2", lambda: inspect_m2(root)),
    }
    if validation is not None:
        sections["development_validation"] = _section("Validación ejecutada", lambda: validation)
    return {"schema_version": 1, "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "scope": "temporary development evidence; not external validation",
            "state": "COMPLETE" if all(x["state"] == "OK" for x in sections.values()) else "PARTIAL",
            "no_training_no_acquisition_no_activation": True, "sections": sections,
            "sharing": "Review this JSON before sharing; no raw samples, credentials, env dump, models or logs attached"}


def write_snapshot(root: Path = PROJECT_ROOT, *, validation=None) -> Path:
    root = root.resolve()
    report = collect_snapshot(root) if validation is None else collect_snapshot(root, validation=validation)
    sections = report.get("sections", {})
    failed = report.get("state") == "ERROR" or any(
        section.get("state") == "ERROR" for section in sections.values())
    directory = diagnostic_result_root(root / "results", "software", "development")
    return write_json(directory / ("last_failed" if failed else "latest") / "development_report.json", report)


def run_interactive() -> None:
    print("\nEVIDENCIAS DE DESARROLLO (TEMPORAL)")
    print("Suite local, comprobaciones y benchmark sintético CPU/GPU (si disponible), sin descarga externa, entrenamiento definitivo, cambio de modelos ni envío de información.")
    from lithiumscope.tools.inspection.development.validation import run_development_validation
    validation = run_development_validation(PROJECT_ROOT,include_benchmark=True)
    path = write_snapshot(validation=validation)
    report = json.loads(path.read_text(encoding="utf-8"))
    print(f"\nEstado: {report['state']}")
    for name, section in report["sections"].items():
        print(f"  {name:<16} {section['state']}")
    for record in report["sections"].get("inventory", {}).get("files", []):
        if record["state"] != "OK":
            print(f"  [PENDIENTE] {record.get('path', 'archivo no disponible')}: {record['state']}")
    print(f"\nInforme para compartir (revise primero su contenido): {path.relative_to(PROJECT_ROOT.resolve())}")
    print("Los logs y datos originales no se adjuntan. La suite ejecutada y sus rutas constan en el JSON.")
