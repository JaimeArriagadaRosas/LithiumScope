"""Read sealed phase-5 parameters; never resume or reuse the full-cohort study."""
from __future__ import annotations

import numpy as np

from lithiumscope.core.execution.checkpoints import read_checkpoint_evidence
from lithiumscope.model_1.fine_tuning.contracts import SOURCE_RUN, FAMILIES, POLICY, DIAGNOSIS
from lithiumscope.model_1.fine_tuning.reference import load_competition
from lithiumscope.model_1.fine_tuning.storage_layout import BASE, artifact, require_migrated


def recover_fold_centers(reader, run_id, tables, families=FAMILIES):
    centers = {}
    run = reader.root / "results/model_1/runs" / run_id / "checkpoints"
    for family in families:
        variant = family + "__identity"
        folder = run / variant
        marker = read_checkpoint_evidence(reader.checked(folder / "checkpoint_identity.json"))
        identity = marker.get("identity")
        if (marker.get("algorithm") != variant or not isinstance(identity, str)
                or len(identity) != 64 or any(c not in "0123456789abcdef" for c in identity)):
            raise ValueError("Checkpoint identity differs")
        centers[family] = {}
        for fold in range(1, POLICY.outer_folds + 1):
            payload = read_checkpoint_evidence(reader.checked(folder / f"fold_{fold:02d}.json"))
            part = tables[variant].loc[lambda x: x.outer_fold.eq(fold)].set_index("row_position")
            indices = payload["test_indices"]
            if (payload.get("_evaluation_identity") != identity or payload.get("fold") != fold
                    or len(indices) != len(part) or len(set(indices)) != len(indices)
                    or set(indices) != set(part.index)
                    or not np.allclose(payload["predictions"], part.loc[indices, "Li_icpms_predicted"],
                                       rtol=0, atol=1e-8)):
                raise ValueError("Checkpoint does not match verified OOF")
            params = payload.get("params")
            if not isinstance(params, dict) or not params.get("treatment_policy"):
                raise ValueError("Missing TRAIN-only phase-5 parameters")
            centers[family][str(fold)] = params
    reader.verify()
    return centers


def inspect_parameters(root):
    reader, record, _, _, _, tables = load_competition(root, SOURCE_RUN)
    folder = artifact(reader.root / BASE, "diagnosis", DIAGNOSIS)
    diagnosis = reader.json(folder / "manifest.json")
    if (diagnosis.get("state") != "complete" or diagnosis.get("source_run") != SOURCE_RUN
            or diagnosis.get("source_commit") != record["runtime"]["git_commit"]
            or diagnosis.get("fits") != 0 or diagnosis.get("partition_changed") is not False
            or diagnosis.get("promotion") is not False
            or diagnosis.get("inputs") != {k: v for k, v in reader.hashes.items()
                                            if k != (folder / "manifest.json").relative_to(reader.root).as_posix()}):
        raise ValueError("Reviewed diagnosis does not match the source evidence")
    expected = {"diagnosis_report.xlsx", "feature_shift.csv", "fold_metrics.csv", "fold_support.csv",
                "group_errors.csv", "paired_predictions.csv", "ranking.csv", "source_errors.csv",
                "summary.csv", "tail_errors.csv", "worst_rows.csv"}
    if set(diagnosis["outputs"]) != expected:
        raise ValueError("Incomplete or unexpected diagnostic outputs")
    for name, digest in diagnosis["outputs"].items():
        reader.checked(folder / name, digest)
    centers = recover_fold_centers(reader, SOURCE_RUN, tables)
    return {"state": "complete", "scope": "same_outer_fold_train_only",
            "source_run": SOURCE_RUN, "policy": POLICY.contract(),
            "centers": centers, "inputs": reader.hashes,
            "fits": 0, "full_cohort_params_reused": False}


if __name__ == "__main__":
    from datetime import datetime, timezone
    from uuid import uuid4
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.results.atomic_exports import write_json

    report = inspect_parameters(PROJECT_ROOT)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    from lithiumscope.model_1.fine_tuning.pipeline import _safe_directory
    require_migrated(PROJECT_ROOT / BASE)
    destination = artifact(PROJECT_ROOT / BASE, "parameters", f"parameters_{stamp}_{uuid4().hex[:8]}")
    _safe_directory(destination.parent, PROJECT_ROOT.resolve())
    destination.mkdir(parents=True, exist_ok=False)
    print(f"Parámetros verificados: {write_json(destination / 'parameter_recovery.json', report)}")
