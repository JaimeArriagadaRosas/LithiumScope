"""Read the reviewed phase-4B reference archive without fitting any model."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import DATA_DIR, RESULTS_DIR
from lithiumscope.core.scientific.evaluation.fold_profiles import fold_protocol

RUN = "20261128T140304_53dc238d"
MANIFEST_SHA = "0ca38f9795abbe7ba112e41b0442a2f311fba55d0fc82ddecb756490a58963cf"
SOURCE_SHA = "94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94"
FOLD_SHA = "fa8c1d4b66d48b39af625b937a44bf0e5539e8b2c0b8f61ad9c81ba143d76da9"
REFERENCES = ("archived_svm", "archived_rf", "hgb_canonical", "rf_recent_reference")
OUTPUTS = {"decision.json", "fit_trace.json", "predictions.csv", "publication_diagnostics.csv",
           "publication_membership.csv", "summary.csv", "support.csv"}


def _checked(path, expected):
    if path.is_symlink() or not path.is_file() or file_sha256(path) != expected:
        raise ValueError(f"Reviewed reference evidence differs: {path}")
    return path


def align_references(table, y, groups, splits):
    """Align each OOF by explicit row ID, fold, group and truth, never file order."""
    ids = pd.Index(y.index.astype(str))
    if not ids.is_unique or not y.index.equals(groups.index) or groups.isna().any():
        raise ValueError("Invalid live observation identity")
    fold_ids = np.zeros(len(y), dtype=int)
    for fold, (train, test) in enumerate(splits, 1):
        train, test = np.asarray(train), np.asarray(test)
        if (not len(train) or not len(test) or len(np.unique(np.r_[train, test])) != len(y)
                or len(train) + len(test) != len(y) or np.any(np.r_[train, test] < 0)
                or np.any(np.r_[train, test] >= len(y)) or np.any(fold_ids[test])
                or set(groups.iloc[train]) & set(groups.iloc[test])):
            raise ValueError("Invalid or overlapping spatial partition")
        fold_ids[test] = fold
    if not np.all(fold_ids):
        raise ValueError("Incomplete outer coverage")
    output = {}
    for name in REFERENCES:
        part = table.loc[table.protocol.eq("spatial") & table.policy.eq(name)]
        if len(part) != len(ids) or not part.row_id.is_unique or set(part.row_id) != set(ids):
            raise ValueError(f"Reference identities differ: {name}")
        part = part.set_index("row_id").reindex(ids)
        pred = part.prediction.to_numpy(float)
        if (not np.array_equal(part.fold, fold_ids)
                or not np.array_equal(part.group.astype(str), groups.astype(str))
                or not np.allclose(part.truth, y, rtol=0, atol=1e-8)
                or not np.isfinite(pred).all() or (name != "archived_svm" and (pred < 0).any())):
            raise ValueError(f"Reference fold, truth, group or prediction differs: {name}")
        output[name] = pred
    return output


def verify_prepared_snapshot(prepared, manifest, *, root, data_root):
    checkpoint = manifest["data_closure_checkpoint"]
    folder = Path(root) / "model_1/data_preparation/preparation" / "preparation_20261128T124459_687884Z_45f50894"
    preparation = json.loads(_checked(folder / "manifest.json",
                                      checkpoint["preparation_manifest_sha256"]).read_text(encoding="utf-8"))
    identity = preparation["prepared_identity"]
    if len(identity) != 64 or any(c not in "0123456789abcdef" for c in identity):
        raise ValueError("Invalid prepared snapshot identity")
    snapshot = Path(data_root) / "processed/model_1/prepared_versions" / identity
    meta = json.loads(_checked(snapshot / "manifest.json",
                              preparation["prepared_manifest_sha256"]).read_text(encoding="utf-8"))
    if (meta["identity"] != identity or meta["state"] != "complete"
            or meta["source_sha256"] != SOURCE_SHA or meta["model_group"] != "model_1"
            or meta["fitted_transform"] is not False or meta["synthetic_rows"] != 0
            or set(meta["artifacts"]) != {"prepared.json", "row_audit.csv"}):
        raise ValueError("Reviewed prepared snapshot scope differs")
    for name, digest in meta["artifacts"].items():
        _checked(snapshot / name, digest)
    data = json.loads((snapshot / "prepared.json").read_text(encoding="utf-8"))
    x, y, groups = prepared.x, prepared.y, prepared.groups
    from lithiumscope.core.scientific.data.eda_statistics import source_series
    if (data["row_ids"] != x.index.astype(str).tolist() or data["columns"] != list(x.columns)
            or data["numeric"] != list(prepared.schema.numeric)
            or data["categorical"] != list(prepared.schema.categorical)
            or data["groups"] != groups.astype(str).tolist()
            or data["sources"] != source_series(prepared.frame).astype(str).tolist()
            or data["eligible"] != [True] * len(x)
            or not np.array_equal(data["target"], y.to_numpy(float))):
        raise ValueError("Prepared snapshot observation contract differs")
    expected = pd.DataFrame(data["values"], columns=data["columns"], index=x.index)
    for name in data["numeric"]:
        expected[name] = pd.to_numeric(expected[name], errors="raise").astype(float)
    for name in data["categorical"]:
        expected[name] = expected[name].astype(object).where(expected[name].notna(), np.nan)
    pd.testing.assert_frame_equal(x, expected, check_dtype=False, check_exact=True)
    _checked(snapshot / "prepared.json", meta["artifacts"]["prepared.json"])
    return identity


def verify_inference_parity(prepared):
    from lithiumscope.model_1.preparation.prediction_data import prepare_prediction_data
    from lithiumscope.model_1.schema import validate_training_schema
    validate_training_schema(prepared.target, prepared.schema.numeric, prepared.schema.categorical)
    raw = prepared.raw_frame.loc[prepared.x.index].drop(columns=[prepared.target])
    inferred = prepare_prediction_data(raw, "common", prepared.schema)
    pd.testing.assert_frame_equal(inferred, prepared.x, check_dtype=False,
                                  check_exact=False, rtol=1e-10, atol=1e-10)


def load_reference_checkpoint(source, prepared, *, root=RESULTS_DIR, data_root=DATA_DIR):
    """Fail closed before fitting if reviewed source, archive or live partition differs."""
    _checked(Path(source), SOURCE_SHA)
    folder = Path(root) / "model_1/experiments/integration/spatial_recovery" / RUN
    path = _checked(folder / "manifest.json", MANIFEST_SHA)
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if (manifest["state"] != "complete" or manifest["source_sha256"] != SOURCE_SHA
            or manifest["fits"] != 10 or manifest["new_training_rows"] != 0
            or manifest["models_saved"] is not False or manifest["promotion"] is not False
            or manifest["independent_holdout"] is not False
            or manifest["decision"]["reference_review_eligible"] is not False
            or set(manifest["outputs"]) != OUTPUTS):
        raise ValueError("Reviewed phase-4B scope differs")
    for name, digest in manifest["outputs"].items():
        _checked(folder / name, digest)
    x, y, groups = prepared.x, prepared.y, prepared.groups
    if (groups is None or (len(x), len(x.columns), groups.nunique()) != (3420, 33, 244)
            or list(x.columns) != manifest["inference_parity"]["columns"]
            or not x.index.equals(y.index) or not x.index.equals(groups.index)):
        raise ValueError("Canonical training schema or cohort differs")
    protocol = fold_protocol(x, y, groups, prepared.outer_splits, strategy="group_kfold_spatial")
    if (protocol["identity_sha256"] != FOLD_SHA
            or protocol != manifest["data_closure_checkpoint"]["development_protocol"]):
        raise ValueError("Reviewed spatial partition identity differs")
    snapshot_identity = verify_prepared_snapshot(prepared, manifest, root=root, data_root=data_root)
    verify_inference_parity(prepared)
    table = pd.read_csv(folder / "predictions.csv", dtype={"row_id": str, "group": str},
                        float_precision="round_trip")
    if len(table) != 50358:
        raise ValueError("Reviewed prediction archive incomplete")
    references = align_references(table, y, groups, prepared.outer_splits)
    # Validate the reference archive again after reading to detect concurrent changes.
    _checked(folder / "predictions.csv", manifest["outputs"]["predictions.csv"])
    return references, {"run_id": RUN, "manifest_sha256": MANIFEST_SHA,
                        "source_sha256": SOURCE_SHA, "development_protocol": protocol,
                        "references": list(REFERENCES), "prepared_identity": snapshot_identity,
                        "inference_parity": True, "independent_holdout": False}
