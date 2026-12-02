"""Verify archived reference identities and align the completed phase-5 OOF."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.organization.relocations import canonical_reference
from lithiumscope.model_1.validation.reference_checkpoint import (
    RUN, MANIFEST_SHA, SOURCE_SHA, FOLD_SHA, REFERENCES, OUTPUTS,
)

FAMILIES = {"random_forest", "xgboost", "svm", "tabnet", "hist_gradient_boosting", "catboost"}


class Reader:
    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        self.hashes = {}
        self._restored = None

    def checked(self, path, expected=None):
        relative = Path(path).relative_to(self.root)
        if ".." in relative.parts:
            raise ValueError("Invalid evidence path")
        canonical = Path(canonical_reference(relative.as_posix()))
        if not (self.root / canonical).exists() and (self.root / relative).exists():
            canonical = relative
        current = self.root / canonical
        if not current.exists() and current.suffix == ".csv" and (
                "eda" in canonical.parts or (current.parent / "report_tables.json").is_file()):
            from tempfile import TemporaryDirectory
            from lithiumscope.results.organization.eda_tables import logical_csv_bytes
            from lithiumscope.results.packaging.cache_policy import safe_path
            current = safe_path(self.root, canonical.as_posix())
            if (current.parent / "report_tables.json").is_file():
                from lithiumscope.results.organization.sealed_reports import logical_report_csv
                data = logical_report_csv(current)
            else:
                data = logical_csv_bytes(current)
            if self._restored is None:
                self._restored = TemporaryDirectory(prefix="lithiumscope-evidence-")
            current = Path(self._restored.name) / sha256(relative.as_posix().encode()).hexdigest() / current.name
            current.parent.mkdir(parents=True, exist_ok=True)
            current.write_bytes(data)
        else:
            current = self.root
            for part in canonical.parts:
                current /= part
                info = current.lstat()
                if current.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
                    raise ValueError("Linked evidence is not accepted")
            if not current.is_file():
                raise ValueError("Expected evidence file")
        digest = file_sha256(current)
        key = relative.as_posix()
        if (expected is not None and digest != expected) or self.hashes.get(key, digest) != digest:
            raise ValueError(f"Evidence hash differs: {key}")
        self.hashes[key] = digest
        return current

    def json(self, path, expected=None):
        return json.loads(self.checked(path, expected).read_text(encoding="utf-8"))

    def csv(self, path, expected=None, **kwargs):
        return pd.read_csv(self.checked(path, expected), float_precision="round_trip", **kwargs)

    def verify(self):
        for name, digest in list(self.hashes.items()):
            self.checked(self.root / name, digest)


def align_oof(frame, reference, source_hash=SOURCE_SHA):
    columns = {"row_index", "row_position", "outer_fold", "spatial_group",
               "Li_icpms_real", "Li_icpms_predicted"}
    if not columns <= set(frame):
        raise ValueError("Missing OOF fields")
    frame = frame.copy()
    frame["row_index"] = frame.row_index.astype(str)
    if len(frame) != len(reference) or not frame.row_index.is_unique or set(frame.row_index) != set(reference.index):
        raise ValueError("OOF observation identities differ")
    frame = frame.set_index("row_index").loc[reference.index].reset_index()
    if (not np.array_equal(frame.outer_fold, reference.outer_fold)
            or not np.array_equal(frame.spatial_group.astype(str), reference.spatial_group.astype(str))
            or not np.array_equal(frame.row_position, reference.row_position)
            or not np.allclose(frame.Li_icpms_real, reference.Li_icpms_real, atol=1e-8, rtol=0)
            or not np.isfinite(frame.Li_icpms_predicted).all()):
        raise ValueError("OOF partition, truth, position or prediction differs")
    if "source_row_id" in frame:
        expected = [sha256(f"{source_hash}:{idx}".encode()).hexdigest() for idx in frame.row_index]
        if frame.source_row_id.tolist() != expected:
            raise ValueError("Source row hashes differ")
    if "source_dataset" in reference:
        frame["source_dataset"] = reference.source_dataset.to_numpy()
    return frame


def load_competition(root, run_id):
    if not run_id.startswith("training_") or not run_id.replace("_", "").isalnum():
        raise ValueError("Invalid training run identity")
    reader = Reader(root)
    run = reader.root / "results/model_1/runs" / run_id
    record = reader.json(run / "run.json")
    preflight = reader.json(run / "manifests/phase5_reference_preflight.json")
    if (record["run_id"] != run_id or record["model_group"] != "model_1"
            or record["state"] not in {"partial", "completed"}
            or record["summary"]["dataset_sha256"] != SOURCE_SHA
            or preflight["manifest_sha256"] != MANIFEST_SHA
            or preflight["source_sha256"] != SOURCE_SHA
            or preflight["development_protocol"]["identity_sha256"] != FOLD_SHA):
        raise ValueError("Not a reviewed phase-5 run")
    archive = reader.root / "results/generalization/model_1_integral_spatial_recovery" / RUN
    manifest = reader.json(archive / "manifest.json", MANIFEST_SHA)
    closure = manifest["data_closure_checkpoint"]
    if set(manifest["outputs"]) != OUTPUTS or closure["development_protocol"] != preflight["development_protocol"]:
        raise ValueError("Archive protocol differs")
    historic = reader.csv(archive / "predictions.csv", manifest["outputs"]["predictions.csv"],
                          dtype={"row_id": str, "group": str})
    preparation = reader.json(reader.root / "results/model_1/final_data_preparation/preparation_20261128T124459_687884Z_45f50894/manifest.json",
                              closure["preparation_manifest_sha256"])
    identity = preparation["prepared_identity"]
    if identity != preflight["prepared_identity"] or len(identity) != 64 or any(c not in "0123456789abcdef" for c in identity):
        raise ValueError("Snapshot identity differs")
    folder = reader.root / "data/processed/model_1/prepared_versions" / identity
    meta = reader.json(folder / "manifest.json", preparation["prepared_manifest_sha256"])
    if meta["identity"] != identity or meta["source_sha256"] != SOURCE_SHA or meta["state"] != "complete":
        raise ValueError("Snapshot metadata differs")
    snapshot = reader.json(folder / "prepared.json", meta["artifacts"]["prepared.json"])
    ids = pd.Index(snapshot["row_ids"], dtype=str, name="row_index")
    reference = pd.DataFrame({"row_position": np.arange(len(ids)),
                              "spatial_group": snapshot["groups"], "Li_icpms_real": snapshot["target"],
                              "source_dataset": snapshot["sources"]}, index=ids)
    if len(reference) != 3420 or not ids.is_unique or reference.spatial_group.nunique() != 244:
        raise ValueError("Canonical cohort differs")
    tables = {}
    for name in REFERENCES:
        part = historic.loc[historic.protocol.eq("spatial") & historic.policy.eq(name)].set_index("row_id")
        if not part.index.is_unique or set(part.index) != set(ids):
            raise ValueError("Reference observation identities differ")
        part = part.loc[ids]
        if (not np.array_equal(part.group.astype(str), reference.spatial_group.astype(str))
                or not np.allclose(part.truth, reference.Li_icpms_real, atol=1e-8, rtol=0)
                or not np.isfinite(part.prediction).all()):
            raise ValueError("Reference observations differ")
        if "outer_fold" not in reference:
            reference["outer_fold"] = part.fold.to_numpy()
        elif not np.array_equal(part.fold, reference.outer_fold):
            raise ValueError("Archived folds differ")
        tables[name] = reference.reset_index().assign(Li_icpms_predicted=part.prediction.to_numpy())
    if set(reference.outer_fold) != set(range(1, 6)) or reference.groupby("spatial_group").outer_fold.nunique().max() != 1:
        raise ValueError("Invalid group allocation")
    ranking = reader.csv(run / "tables/competition_ranking.csv")
    candidates = ranking.loc[ranking.status.eq("ok") & ~ranking.is_baseline.eq(True)]
    if len(candidates) != 6 or not candidates.algorithm.is_unique or set(candidates.base_algorithm) != FAMILIES:
        raise ValueError("Expected all six candidate families")
    for name in candidates.algorithm:
        if not isinstance(name, str) or not name.replace("_", "").isalnum():
            raise ValueError("Invalid variant identity")
        tables[name] = align_oof(reader.csv(run / "tables" / f"oof_predictions_{name}.csv",
                                           dtype={"row_index": str, "spatial_group": str}), reference)
    baseline = reader.csv(run / "tables/baseline_oof_predictions.csv",
                          dtype={"row_index": str, "spatial_group": str})
    for name in ("baseline_mean", "baseline_median"):
        tables[name] = align_oof(baseline.loc[baseline.algorithm.eq(name)], reference)
    gate = reader.json(run / "manifests/phase5_reference_gate.json")
    if gate["independent_holdout"] is not False or gate["release_eligible"] is not False:
        raise ValueError("Unexpected release claim")
    reader.verify()
    return reader, record, reference, snapshot, ranking, tables
