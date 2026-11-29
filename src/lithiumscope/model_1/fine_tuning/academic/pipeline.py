"""Orchestrate a separate academic run with explicit development authorization."""
from __future__ import annotations

from dataclasses import asdict
import json

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.model_1.fine_tuning.academic.protocol import academic_contract
from lithiumscope.model_1.fine_tuning.contracts import FAMILIES
from lithiumscope.model_1.fine_tuning.optimization import exclusive_study


def run_academic(device):
    if not academic_contract()["execution_authorized"]:
        raise RuntimeError("Academic refinement execution is not authorized")
    from lithiumscope.model_1.fine_tuning.preflight import verify_preflight
    return execute_verified_academic(verify_preflight(), device)


def execute_verified_academic(verified, device, *, confirmed=False):
    """Authorized development orchestration, independent of spatial results."""
    if confirmed is not True:
        raise RuntimeError("Academic refinement execution is not authorized")
    from lithiumscope.core.execution.tracker import ExperimentTracker
    from lithiumscope.core.states import RunState
    from lithiumscope.core.logging.session import run_log
    from lithiumscope.model_1.fine_tuning.pipeline import _safe_directory, _verify_inputs
    from lithiumscope.model_1.fine_tuning.reference import Reader
    from lithiumscope.model_1.fine_tuning.academic.evaluation import evaluate_academic_family
    from lithiumscope.model_1.fine_tuning.academic.evidence import OUTPUTS, compare_academic, publish_academic
    from lithiumscope.model_1.fine_tuning.execution_support import refinement_stage
    from lithiumscope.model_1.fine_tuning.academic.protocol import FOLDS, TRIALS
    from lithiumscope.core.paths import project_relative_path

    root = PROJECT_ROOT.resolve()
    data = verified.academic
    contract = json.loads(json.dumps({"academic": data.report, "source_sha256": verified.report["source_sha256"],
                                     "code_signature": verified.report["code_signature"],
                                     "environment": verified.report["environment"],
                                     "device": asdict(device), "execution_authorized": True,
                                     "authorization_scope": "development_only"}, allow_nan=False))
    identity = canonical_json_hash(contract)
    directory = _safe_directory(root / "results/model_1/fine_tuning" / f"academic_{identity[:20]}", root)
    with exclusive_study(directory / "execution"):
        _verify_inputs(verified.report, root)
        manifest_path = directory / "evidence/manifest.json"
        if manifest_path.exists():
            reader = Reader(root)
            manifest = reader.json(manifest_path)
            if (manifest["contract"] != contract or manifest["state"] != "complete"
                    or set(manifest["outputs"]) != OUTPUTS
                    or any(manifest[k] is not False for k in ("promotion", "release_eligible",
                                                             "direct_comparability", "full_cohort_fit",
                                                             "independent_holdout", "models_saved"))):
                raise ValueError("Completed academic evidence contract differs")
            for name, digest in manifest["outputs"].items():
                reader.checked(manifest_path.parent / name, digest)
            reader.verify()
            return directory
        tracker = (ExperimentTracker.load(directory) if (directory / "run.json").exists()
                   else ExperimentTracker(directory, directory.name, "model_1"))
        if tracker.payload["summary"].get("training_signature", identity) != identity:
            raise ValueError("Academic run identity differs")
        tracker.attach_summary(training_signature=identity, scope="academic_fine_tuning", promotion=False)
        tracker.set_state(RunState.RUNNING)
        try:
            results = {}
            with run_log("training", "model_1_academic_refinement") as log_path:
                tracker.attach_summary(operation_log=project_relative_path(log_path),
                                       resources_log=project_relative_path(log_path.parent / "resources.jsonl"))
                for family in FAMILIES:
                    _verify_inputs(verified.report, root)
                    tracker.event("family_started", algorithm=family)
                    with refinement_stage(data.x, data.schema, family, stage="academic_refinement",
                                          inner_fits=FOLDS * FOLDS * TRIALS, outer_fits=FOLDS):
                        results[family] = evaluate_academic_family(data, family, device, directory / "checkpoints")
                    tracker.event("family_completed", algorithm=family)
                sheets, reports = compare_academic(data, results)
                _verify_inputs(verified.report, root)
                publish_academic(directory / "evidence", sheets, reports, contract)
                tracker.set_state(RunState.COMPLETED, release_eligible=False, models_saved=False)
        except BaseException as exc:
            tracker.set_state(RunState.CANCELLED if isinstance(exc, (KeyboardInterrupt, SystemExit))
                              else RunState.PARTIAL, failure_type=type(exc).__name__)
            raise
    return directory
