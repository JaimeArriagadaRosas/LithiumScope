"""Select compact scientific evidence, preserving source identities."""
from __future__ import annotations

from pathlib import Path
from datetime import datetime
import re

from lithiumscope.results.organization.run_paths import eda_directories, canonical_eda_reference
from lithiumscope.core.hashing import file_sha256
from lithiumscope.results.packaging.cache_policy import safe_path
from lithiumscope.results.packaging.inventory import reparse
from .selection import read, run_dir

TEXT = {".json", ".csv", ".yaml", ".yml", ".md", ".txt", ".log", ".jsonl", ".xml"}
OPTIMIZATION = {".db", ".sqlite", ".sqlite3"}
ALLOWED = TEXT | OPTIMIZATION | {".png", ".svg", ".xlsx"}
DATA_TABLES = ("pipeline_steps", "model_1_feature_manifest", "stage_", "source_observation",
               "coordinate_alias", "dataset_describe", "preprocessing", "prepared_sample")
VALIDATION = ("oof_predictions", "fold_metrics", "baseline_", "geographic_baseline",
              "old_release_protocol", "reliability", "three_zone", "high_lithium",
              "prepared_stratified", "prepared_generalization", "winner_operating",
              "reduced_spatial", "winner_feature_importance", "final_evaluation")
EDA_FIGURES = {"lithium_distribution.png", "feature_missingness.png", "sample_locations.png",
               "target_correlations.png", "label_sensitivity.png", "scene_cloud_vs_local_validity.png"}


def files(folder):
    if not folder.is_dir():
        return
    for path in sorted(folder.rglob("*")):
        if reparse(path):
            raise ValueError(f"Linked evidence: {path.name}")
        if path.is_file() and path.suffix.lower() in ALLOWED:
            yield path


class Inventory:
    def __init__(self, root):
        self.root = root
        self.sources = {}
        self.notes = []

    def add(self, source, member):
        if not source.is_file():
            raise ValueError(f"Missing evidence: {source.name}")
        rel = source.relative_to(self.root).as_posix()
        safe_path(self.root, rel)
        if source.suffix.lower() not in ALLOWED:
            raise ValueError(f"Unsupported evidence: {source.name}")
        self.sources.setdefault(rel, member)

    def group(self, folder, target, predicate=lambda path: True):
        for path in files(folder):
            relative = path.relative_to(folder)
            if predicate(relative):
                self.add(path, f"{target}/{relative.as_posix()}")


def run_evidence(inv, model, item, final, control=False):
    identity = item["run_id"]
    folder = run_dir(inv.root, model, identity)
    summary = item["summary"]
    stage = "04_fine_tuning" if identity == final or summary.get("refinement_source") or summary.get("reference_run") else "03_training"
    target = f"{model}/{stage}/{identity}"
    inv.add(folder / "run.json", target + "/run.json")
    # Exact configuration snapshots preserve the original configuration manifest.
    inv.group(folder / "config", f"{target}/config")
    inv.group(folder / "manifests", target + "/manifests", lambda p: not p.name.startswith("resource_plan"))
    inv.group(folder / "checkpoints", target + "/optimization",
              lambda p: p.suffix in OPTIMIZATION or p.name.startswith(("fold_", "optuna_", "algorithm", "checkpoint_identity")))
    from lithiumscope.results.organization.candidate_diagnostics import (
        BOOK as CANDIDATE_BOOK, CATALOG as CANDIDATE_CATALOG, verify_candidate_diagnostics,
    )
    if (folder / "tables" / CANDIDATE_CATALOG).is_file() and not control:
        verify_candidate_diagnostics(folder / "tables")
        for name in (CANDIDATE_BOOK, CANDIDATE_CATALOG):
            inv.add(folder / "tables" / name, target + "/diagnostics/" + name)
    for path in files(folder / "tables"):
        name = path.name
        if name in {CANDIDATE_BOOK, CANDIDATE_CATALOG}:
            continue
        if name.startswith(DATA_TABLES):
            location = f"{model}/01_data/{identity}/tables"
        elif name.startswith(VALIDATION) and identity == final:
            location = f"{model}/05_validation/{identity}/tables"
        else:
            location = target + "/tables"
        if control and not name.startswith(("weighting", "refinement", "competition_ranking", "fold_metrics", "oof_predictions")):
            continue
        if name in {"EVIDENCE_REPORT_STATUS.md", "evidence_report_status.json"}:
            continue
        inv.add(path, f"{location}/{name}")
    if identity == final:
        inv.group(folder / "figures", f"{model}/05_validation/{identity}/figures")
        inv.group(folder / "scientific_diagnostics", f"{model}/05_validation/{identity}/diagnostics")
    meta = inv.root / "models" / model / "trained" / identity / "metadata.json"
    if meta.is_file():
        inv.add(meta, f"{model}/05_validation/{identity}/metadata.json" if identity == final else target + "/metadata.json")


def eda_evidence(inv, model, folder, *, reference=False):
    from lithiumscope.results.organization.eda_tables import verify_catalog, CATALOG
    target = f"{model}/02_eda/{folder.name}"
    logical, books = verify_catalog(folder)
    if logical:
        inv.add(folder / CATALOG, target + "/" + CATALOG)
        for name in books:
            inv.add(folder / name, f"{target}/{name}")
    inv.group(folder, target,
              lambda p: (p.suffix in TEXT or p.name in EDA_FIGURES)
              and (not reference or p.name in {"manifest.json", "diagnosis.json", CATALOG}
                   or p.name.startswith(("cohort_", "outer_", "patch_", "sample_", "scene_", "qa_", "label_"))))


def preparation(inv, model, final):
    root = inv.root
    completed = [p for p in eda_directories(root / "results", model)
                 if (p / "manifest.json").is_file() and read(p / "manifest.json").get("state") == "completed"]
    if not completed:
        raise ValueError(f"Missing EDA for {model}")
    latest = max(completed, key=lambda p: p.name)
    eda_evidence(inv, model, latest)
    if model == "model_2":
        manifest = read(run_dir(root, model, final) / "manifests/dataset_manifest.json")
        raw = manifest["source_path"].replace("\\", "/")
        anchor = "/".join(("", "results", ""))
        if anchor in raw:
            raw = "results/" + raw.split(anchor, 1)[1]
        prepared = safe_path(root, raw).parent
        if file_sha256(safe_path(root, raw)) != manifest["source_sha256"]:
            raise ValueError("Prepared M2 population hash differs")
        value = read(prepared / "manifest.json")
        allowed = {"manifest.json", "prepared_manifest.csv", "folds.json", "source_decisions.json",
                   "source_provenance.csv", "quality.csv", "historical_recovery.csv",
                   "acquisition_review.csv", "ndre_stability_review.csv", "treatment_plan.json",
                   "preventive_treatments.json", "preventive_treatments.csv", "site_treatment_review.csv",
                   "fold_site_treatments.csv", "fold_site_treatment_summary.csv", "outer_spatial_summary.csv",
                   "population_before_acquisition.json", "population_after_acquisition.json"}
        inv.group(prepared, f"{model}/01_data/{prepared.name}", lambda p: p.as_posix() in allowed)
        ref = safe_path(root, canonical_eda_reference(value["eda_path"]))
        if not ref.exists():
            ref = safe_path(root, value["eda_path"])
        if ref != latest:
            eda_evidence(inv, model, ref, reference=True)
        source = safe_path(root, value["source_inventory_path"])
        inv.group(source, f"{model}/01_data/source_inventory",
                  lambda p: p.name in {"manifest.json", "diagnosis.json", "source_inventory.csv",
                                      "source_summary.csv", "source_decisions.json"})
        inv.notes.append("M2 prepared row manifest retained; feature matrix and satellite pixels excluded.")
    else:
        base = root / "results/model_1/data_preparation"
        inv.group(base, "model_1/01_data/preparation",
                  lambda p: p.name in {"manifest.json", "data_closure.json", "source_decisions.json",
                                      "treatment_decisions.json", "partitions.json", "transform_contracts.json"})
        inv.notes.append("M1 training population is recorded in final folds and OOF tables; raw input excluded.")


def logs(inv, models):
    for model, selection in models.items():
        for identity, item in selection["runs"].items():
            summary = item["summary"]
            stage = "04_fine_tuning" if summary.get("refinement_source") or summary.get("reference_run") else "03_training"
            direct = summary.get("training_session_log")
            found = set()
            if direct and direct.startswith("logs/"):
                found.add(safe_path(inv.root, direct))
            # M1 refinement records can lack training_session_log; resolve operation text by exact run ID.
            for op in (inv.root / "logs/sessions").glob("*/operations/*"):
                for name in ("operation.json", "operation.log"):
                    path = op / name
                    if path.is_file() and identity in path.read_text(encoding="utf-8", errors="replace"):
                        found.add(op)
                        break
            for op in sorted(found):
                if not op.is_dir():
                    continue
                inv.group(op, f"{model}/{stage}/{identity}/logs/{op.parent.parent.name}/{op.name}",
                          lambda p: p.name in {"operation.json", "operation.log", "status.json", "runs.json"})
            if not found:
                inv.notes.append(f"No linked operation log found for {identity}.")


def preparation_logs(inv, models):
    # Link completed EDA/preparation operations in the selected development window.
    start = min(item["created_at_utc"] for item in models["model_2"]["runs"].values())
    end = models["model_2"]["final"]["completed_at_utc"]
    eda_paths = [path for path in inv.sources if "/eda/" in path and path.endswith("/manifest.json")]
    stamps = [read(inv.root / path).get("created_at_utc") for path in eda_paths if "model_2/" in path]
    start = min([start] + [stamp for stamp in stamps if stamp])
    for path in (inv.root / "logs/sessions").glob("*/operations/*/operation.json"):
        item = read(path)
        name = item.get("name")
        stamp = item.get("started_at_utc")
        if not stamp or item.get("state") != "completed" or name not in {"M2", "model_2_preparation", "model_2_treatments"}:
            continue
        time = datetime.fromisoformat(stamp)
        # Operation start precedes artifact creation by a short setup interval.
        if (time - datetime.fromisoformat(start)).total_seconds() < -900 or time > datetime.fromisoformat(end):
            continue
        stage = "02_eda" if name == "M2" else "01_data"
        inv.group(path.parent, f"model_2/{stage}/logs/{path.parent.parent.parent.name}/{path.parent.name}",
                  lambda p: p.name in {"operation.json", "operation.log"})


def shared_evidence(inv, models, commit):
    root = inv.root
    # Match both run IDs and model hashes; an old demo is never a substitute.
    demos = []
    for path in (root / "results/model_1/predictions").glob("*/joint/prediction_manifest.json"):
        value = read(path)
        if value.get("mode") != "demonstration":
            continue
        if all(value.get("models", {}).get(model, {}).get("run_id") == item["final"]["run_id"]
               and value["models"][model].get("model_sha256") == item["metadata"]["model_sha256"]
               for model, item in models.items()):
            demos.append(path)
    if demos:
        path = max(demos, key=lambda p: p.parent.parent.name)
        identity = path.parent.parent.name
        for model in models:
            folder = root / "results" / model / "predictions" / identity
            manifest = read(folder / "manifest.json")
            if manifest.get("state") != "complete":
                raise ValueError("Incomplete integrated demonstration")
            inv.group(folder, f"integration/{identity}/{model}",
                      lambda p: p.suffix in TEXT and p.name not in {"dashboard.html"})
        inv.notes.append("Matching integrated demonstration retained; the PDF is distributed separately.")
    else:
        inv.notes.append("Integrated demonstration for the selected pair is pending.")
    tests = []
    for path in (root / "results/tests/validation/runs").glob("*/summary.json"):
        value = read(path)
        if (value.get("git_commit") == commit and value.get("state") == "passed"
                and value.get("exit_code") == 0 and value.get("git_identity_unchanged")
                and not value.get("tracked_worktree_dirty") and not value.get("untracked_code_present")):
            tests.append(path)
    if tests:
        path = max(tests, key=lambda p: p.parent.name)
        inv.group(path.parent, f"software/{path.parent.name}",
                  lambda p: p.name in {"summary.json", "coverage.xml", "junit.xml",
                                      "criterion_evidence.json", "pytest.log", "progress.log"})
    else:
        inv.notes.append("Full software validation for the packaging commit is pending.")


def build_inventory(root, models, required, commit=None):
    inv = Inventory(root)
    for model, selection in models.items():
        final = selection["final"]["run_id"]
        for identity, item in selection["runs"].items():
            run_evidence(inv, model, item, final, control="weighting_comparison" in item["summary"])
        preparation(inv, model, final)
    # Frozen input contracts override optional filtering.
    for rel in required:
        p = safe_path(root, rel)
        parts = Path(rel).parts
        identity = parts[3]
        stage = "03_training" if identity == models["model_2"]["final"]["summary"]["reference_run"] else "04_fine_tuning"
        inv.add(p, f"model_2/{stage}/{identity}/{'/'.join(parts[4:])}")
    logs(inv, models)
    preparation_logs(inv, models)
    for name in ("prediction.yaml", "demonstration.yaml"):
        path = root / "config" / name
        if path.is_file():
            inv.add(path, "integration/config/" + name)
    shared_evidence(inv, models, commit)
    for name in ("M1_CIERRE_CIENTIFICO_20261201.md", "M1_SELECCION_REDUCCION_DATOS_20261129.md"):
        path = root / "docs/scientific/continuity/2026-11-26" / name
        if path.is_file():
            # Original documents remain in the code repository; package refers to them via source provenance.
            inv.notes.append("Decision record in versioned source: " + path.relative_to(root).as_posix())
    return inv
