"""Phase-6 orchestration. Preparation is enabled; scientific execution is gated."""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.model_1.fine_tuning.contracts import FAMILIES, POLICY
from lithiumscope.model_1.fine_tuning.preflight import verify_preflight, refinement_code_signature, refinement_environment
from lithiumscope.model_1.fine_tuning.optimization import exclusive_study
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.model_1.fine_tuning.storage_layout import BASE, area, artifact, require_migrated


def _safe_directory(path, root):
    current = root
    for part in path.relative_to(root).parts:
        current /= part
        if current.exists() or current.is_symlink():
            if (current.is_symlink() or not current.is_dir()
                    or getattr(current.lstat(), "st_file_attributes", 0) & 0x400):
                raise ValueError("Unsafe refinement destination")
        current.mkdir(exist_ok=True)
    return current


def prepare_refinement():
    return _persist_preflight(verify_preflight())


def _persist_preflight(verified):
    root = PROJECT_ROOT.resolve()
    base = _safe_directory(root / BASE, root)
    identity = canonical_json_hash(verified.report)
    require_migrated(base)
    destination = _safe_directory(artifact(base, "preflight", f"preflight_{identity[:16]}"), root)
    existing = destination / "preflight.json"
    if existing.exists():
        if canonical_json_hash(json.loads(existing.read_text(encoding="utf-8"))) != identity:
            raise ValueError("Existing preflight differs from its identity")
        return existing
    path = write_json(destination / "preflight.json", verified.report)
    return path


def _verify_inputs(report, root):
    from lithiumscope.model_1.fine_tuning.reference import Reader
    reader = Reader(root)
    for name, digest in report["inputs"].items():
        reader.checked(root / name, digest)
    reader.verify()
    if (report["code_signature"] != refinement_code_signature()
            or report["environment"] != refinement_environment()):
        raise ValueError("Refinement code or execution environment changed")


def run_refinement(device):
    """Future execution entry; explicitly blocked until local acceptance."""
    if not POLICY.contract()["execution_authorized"]:
        raise RuntimeError("Phase-6 execution is not authorized; run preparation and validation first")
    verified = verify_preflight()
    return _execute_verified(verified, device)


def execution_contract(verified, device, protocol):
    """One identity for discovery, checkpoint resume and publication."""
    common = {"device": asdict(device), "execution_authorized": True,
              "authorization_scope": "development_only"}
    if protocol == "spatial":
        payload = {"preflight": verified.report, **common}
    elif protocol == "academic":
        payload = {"academic": verified.academic.report,
                   "source_sha256": verified.report["source_sha256"],
                   "code_signature": verified.report["code_signature"],
                   "environment": verified.report["environment"], **common}
    else:
        raise ValueError("Unknown refinement protocol")
    return json.loads(json.dumps(payload, allow_nan=False))


def diagnose_campaign(base, verified, device):
    """Never silently launch another budget when an earlier identity exists."""
    require_migrated(base)
    expected = {protocol: artifact(base, protocol, f"{protocol}_{canonical_json_hash(execution_contract(verified, device, protocol))[:20]}")
                for protocol in ("spatial", "academic")}
    for protocol, path in expected.items():
        existing = sorted(area(base, protocol).glob(protocol + "_*"))
        other = [item.name for item in existing if item != path]
        if other:
            raise ValueError(f"Existing {protocol} campaign has a different identity: {', '.join(other)}. "
                             "Preserve its evidence; review changed inputs, code or environment before another campaign.")
        if path.exists():
            _safe_directory(path, base)
            if (path / "evidence/manifest.json").is_file():
                print(f"[VERIFICACIÓN] {protocol}: evidencia publicada; se comprobarán contrato y hashes.", flush=True)
            else:
                print(f"[REANUDACIÓN] {protocol}: se verificarán los checkpoints existentes.", flush=True)
        else:
            print(f"[NUEVO] {protocol}: sin ejecución previa compatible.", flush=True)


def _execute_verified(verified, device, *, confirmed=False):
    if confirmed is not True:
        raise RuntimeError("Phase-6 execution is not authorized")
    from lithiumscope.core.execution.tracker import ExperimentTracker
    from lithiumscope.core.states import RunState
    from lithiumscope.core.logging.session import run_log
    from lithiumscope.model_1.fine_tuning.outer_evaluation import evaluate_family
    from lithiumscope.model_1.fine_tuning.comparison import compare_refinements
    from lithiumscope.model_1.fine_tuning.evidence import publish_comparison
    from lithiumscope.model_1.fine_tuning.extrapolation.protocol import evaluate_extrapolation, VARIANT
    from lithiumscope.model_1.fine_tuning.robustness import evaluate_robustness
    from lithiumscope.model_1.fine_tuning.decision import decide_development
    from lithiumscope.model_1.fine_tuning.execution_support import refinement_stage, progress
    from lithiumscope.core.paths import project_relative_path

    root = PROJECT_ROOT.resolve()
    contract = execution_contract(verified, device, "spatial")
    identity = canonical_json_hash(contract)
    require_migrated(root / BASE)
    directory = _safe_directory(artifact(root / BASE, "spatial", f"spatial_{identity[:20]}"), root)
    with exclusive_study(directory / "execution"):
        manifest_path = directory / "evidence/manifest.json"
        if manifest_path.exists():
            from lithiumscope.model_1.fine_tuning.reference import Reader
            reader = Reader(root)
            manifest = reader.json(manifest_path)
            if (manifest["contract"] != contract or manifest["state"] != "complete"
                    or any(manifest[key] is not False for key in ("promotion", "full_cohort_fit",
                                                                  "independent_holdout", "release_eligible", "models_saved"))):
                raise ValueError("Completed refinement contract differs")
            from lithiumscope.model_1.fine_tuning.evidence import OUTPUTS
            if set(manifest["outputs"]) != OUTPUTS:
                raise ValueError("Incomplete completed refinement evidence")
            for name, digest in manifest["outputs"].items():
                if Path(name).name != name:
                    raise ValueError("Invalid output reference")
                reader.checked(manifest_path.parent / name, digest)
            reader.verify()
            _verify_inputs(verified.report, root)
            print("[RECUPERADO] Protocolo espacial completo; sin nuevos ajustes.", flush=True)
            return directory
        _verify_inputs(verified.report, root)
        tracker = (ExperimentTracker.load(directory) if (directory / "run.json").exists()
                   else ExperimentTracker(directory, directory.name, "model_1"))
        if tracker.payload["summary"].get("training_signature", identity) != identity:
            raise ValueError("Refinement run identity differs")
        tracker.attach_summary(training_signature=identity, scope="fine_tuning", promotion=False)
        tracker.set_state(RunState.RUNNING)
        try:
            results, reports = {}, {}
            with run_log("training", "model_1_spatial_refinement") as log_path:
                tracker.attach_summary(operation_log=project_relative_path(log_path),
                                       resources_log=project_relative_path(log_path.parent / "resources.jsonl"))
                for family in FAMILIES:
                    _verify_inputs(verified.report, root)
                    tracker.event("family_started", algorithm=family)
                    with refinement_stage(verified.prepared.x, verified.prepared.schema, family,
                                          stage="spatial_refinement",
                                          inner_fits=POLICY.outer_folds * POLICY.inner_folds * POLICY.trials_per_outer_fold,
                                          outer_fits=POLICY.outer_folds):
                        result, report = evaluate_family(
                            verified.prepared, verified.reference, family, verified.report["centers"][family],
                            device, directory / "checkpoints")
                    results[result.variant_id] = result
                    reports[result.variant_id] = report
                    tracker.event("family_completed", algorithm=family)
                _verify_inputs(verified.report, root)
                tracker.event("family_started", algorithm=VARIANT)
                with refinement_stage(verified.prepared.x, verified.prepared.schema, "chemical_ridge",
                                      stage="chemical_extrapolation",
                                      inner_fits=verified.report["extrapolation"]["max_inner_fits"],
                                      outer_fits=POLICY.outer_folds):
                    ridge, ridge_trials, ridge_support = evaluate_extrapolation(
                        verified.prepared, verified.reference, directory / "checkpoints")
                results[VARIANT] = ridge
                tracker.event("family_completed", algorithm=VARIANT)
                sheets, gate = compare_refinements(verified.prepared, verified.reference,
                                                   verified.previous_tables, results, verified.config)
                sheets.update(ridge_trials=ridge_trials, ridge_support=ridge_support)
                _verify_inputs(verified.report, root)
                progress("[INICIO] Robustez espacial: máximo 50 ajustes adicionales")
                repeated, stress, shifts = evaluate_robustness(
                    verified.prepared, verified.reference, results, reports, device,
                    directory / "checkpoints")
                extra, decision = decide_development(
                    verified.prepared, verified.reference, verified.previous_tables, results,
                    verified.config, sheets["ranking"], repeated, stress, shifts)
                sheets.update(extra)
                _verify_inputs(verified.report, root)
                publish_comparison(directory / "evidence", sheets, gate, reports, contract, decision=decision)
                tracker.set_state(RunState.COMPLETED, release_eligible=False, models_saved=False)
        except BaseException as exc:
            tracker.set_state(RunState.CANCELLED if isinstance(exc, (KeyboardInterrupt, SystemExit))
                              else RunState.PARTIAL, failure_type=type(exc).__name__)
            raise
    return directory


def run_development_campaign(device, *, confirmed=False):
    """Execute both protocols only after explicit operator authorization and fresh preflight."""
    if confirmed is not True:
        raise RuntimeError("Development campaign execution is not authorized")
    from lithiumscope.model_1.fine_tuning.academic.pipeline import execute_verified_academic
    from lithiumscope.model_1.fine_tuning.finalization import consolidate_development
    verified = verify_preflight()
    report = verified.report
    if (report.get("state") != "complete" or report.get("fits") != 0
            or report.get("promotion") is not False or report.get("partition_changed") is not False
            or verified.academic is None or verified.academic.report != report.get("academic")
            or verified.academic.report.get("state") != "complete"):
        raise ValueError("Incomplete development campaign preflight")
    root = PROJECT_ROOT.resolve()
    base = _safe_directory(root / BASE, root)
    with exclusive_study(base / "campaign"):
        _verify_inputs(report, root)
        diagnose_campaign(base, verified, device)
        _persist_preflight(verified)
        print("[OK] Preflight M1 verificado; continuación automática de campaña.", flush=True)
        spatial = _execute_verified(verified, device, confirmed=True)
        academic = execute_verified_academic(verified, device, confirmed=True)
        return consolidate_development(root, spatial, academic)


def run_candidate_refinement(device):
    """The current menu refines the reviewed candidate through canonical training."""
    from lithiumscope.runtime.preboot import require_full_training_environment
    from lithiumscope.datasets.management.sources.local import local_training_source
    from lithiumscope.model_1.training.competition import run_model_1_competition
    require_full_training_environment("model_1")
    return run_model_1_competition(local_training_source("model_1"), device,
                                   reference_phase=True, candidate_refinement=True)
