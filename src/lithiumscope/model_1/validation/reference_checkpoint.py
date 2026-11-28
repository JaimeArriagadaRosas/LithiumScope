"""Read the reviewed phase-4B reference archive without fitting any model."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.results.eda_protocol import fold_protocol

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
                or not np.isfinite(pred).all() or (pred < 0).any()):
            raise ValueError(f"Reference fold, truth, group or prediction differs: {name}")
        output[name] = pred
    return output


def load_reference_checkpoint(source, prepared, *, root=RESULTS_DIR):
    """Fail closed before fitting if reviewed source, archive or live partition differs."""
    _checked(Path(source), SOURCE_SHA)
    folder = Path(root) / "generalization/model_1_integral_spatial_recovery" / RUN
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
    table = pd.read_csv(folder / "predictions.csv", dtype={"row_id": str, "group": str},
                        float_precision="round_trip")
    if len(table) != 50358:
        raise ValueError("Reviewed prediction archive incomplete")
    references = align_references(table, y, groups, prepared.outer_splits)
    # Validate the reference archive again after reading to detect concurrent changes.
    _checked(folder / "predictions.csv", manifest["outputs"]["predictions.csv"])
    return references, {"run_id": RUN, "manifest_sha256": MANIFEST_SHA,
                        "source_sha256": SOURCE_SHA, "development_protocol": protocol,
                        "references": list(REFERENCES), "independent_holdout": False}
