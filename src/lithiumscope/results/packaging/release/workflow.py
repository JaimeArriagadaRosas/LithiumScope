"""Single execution: selection, protected cleanup, evidence archive, restoration."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import subprocess
from uuid import uuid4

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_policy import assert_idle, safe_path
from . import archive, cleanup, evidence, selection
from lithiumscope.results.organization.folder_review import review_folders, review_topology


def git_head(root):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()


def run(root=PROJECT_ROOT, *, preview_only=False, notify=print):
    root = Path(root).resolve(strict=True)
    assert_idle(root)
    notify("[ETAPA 1] Seleccion e inventario cientifico")
    models, required = selection.select(root)
    commit = git_head(root)
    inventory = evidence.build_inventory(root, models, required, commit)
    protected = set(inventory.sources)
    for key, selected in models.items():
        notify(f"  {key}: {selected['final']['run_id']}")
    notify("[ETAPA 2] Diagnostico de limpieza")
    plan = cleanup.plan(root, models, protected)
    notify(f"  Candidatos elegibles: {len(plan['items'])}")
    organization = review_folders(root / "results")
    topology = review_topology(root / "results")
    notify(f"  Carpetas para revision de organizacion: {len(organization)} (no bloqueante)")
    if preview_only:
        return {"state": "preview", "cleanup": plan, "sources": len(protected), "organization_review": organization, "topology_review": topology}
    identity = "packaging_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8]
    directory = safe_path(root, "results/packaging/packages/" + identity)
    directory.mkdir(parents=True, exist_ok=False)
    try:
        write_json(directory / "cleanup_plan.json", plan)
        write_json(directory / "organization_review.json", {"limit": 10, "findings": organization, "topology": topology})
        notify("[ETAPA 3] Limpieza protegida")
        result = cleanup.apply(root, plan, directory)
        result["empty_directories"] = cleanup.empty_residuals(root, protected)
        write_json(directory / "cleanup_receipt.json", result)
        notify(f"  Grupos retirados: {result['retired']}")
        notify("[ETAPA 4] Empaquetado de evidencia cientifica")
        verification = archive.build(root, directory, inventory, models, required, commit)
        notify("[ETAPA 5] Verificacion y restauracion")
        notify(f"  Archivos restaurados: {verification['workspace_paths_verified']}")
        notify(f"  Paquete: {directory / archive.ARCHIVE}")
        return {"state": "complete", "directory": directory, "cleanup": result, **verification}
    except BaseException:
        write_json(directory / "failure.json", {"state": "incomplete"})
        raise
