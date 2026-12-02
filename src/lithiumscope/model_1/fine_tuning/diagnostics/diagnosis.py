"""Export an auditable diagnostic of an existing competition; no model fits."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from lithiumscope.core.hashing import file_sha256
from lithiumscope.model_1.fine_tuning.reference import load_competition
from lithiumscope.model_1.fine_tuning.diagnostics.fold_diagnostics import fold_support, error_tables, feature_shift
from lithiumscope.results.atomic_exports import write_json, write_table
from lithiumscope.model_1.fine_tuning.storage_layout import BASE, artifact, require_migrated
from lithiumscope.results.excel_exporter import export_workbook


def _check_ranking(ranking, summary):
    lookup = summary.set_index("variant_id")
    for row in ranking.itertuples():
        if row.algorithm not in lookup.index:
            raise ValueError("Ranking variant without predictions")
        for recorded, computed in ((row.rmse_mean, lookup.loc[row.algorithm, "rmse_mean"]),
                                   (row.oof_rmse, lookup.loc[row.algorithm, "rmse"]),
                                   (row.oof_mae, lookup.loc[row.algorithm, "mae"]),
                                   (row.oof_r2, lookup.loc[row.algorithm, "r2"]),
                                   (row.r2_mean, lookup.loc[row.algorithm, "r2_mean"])):
            if not np.isclose(recorded, computed, rtol=1e-8, atol=1e-8):
                raise ValueError(f"Recomputed metrics disagree: {row.algorithm}")


def _paired(tables):
    rows = []
    names = [name for name in tables if name.endswith("__identity")]
    controls = [name for name in tables if name not in names]
    for name in names:
        current = tables[name].Li_icpms_predicted.to_numpy(float)
        for control in controls:
            old = tables[control].Li_icpms_predicted.to_numpy(float)
            rows.append({"variant_id": name, "reference": control, "n": len(old),
                         "exact_equal": bool(np.array_equal(current, old)),
                         "max_abs_difference_ppm": float(np.max(np.abs(current - old))),
                         "mean_abs_difference_ppm": float(np.mean(np.abs(current - old)))})
    return pd.DataFrame(rows)


def run_diagnosis(root, run_id):
    reader, record, reference, snapshot, ranking, tables = load_competition(root, run_id)
    sheets = error_tables(tables)
    _check_ranking(ranking, sheets["summary"])
    sheets = {"fold_support": fold_support(reference), "ranking": ranking,
              **sheets, "feature_shift": feature_shift(reference, snapshot),
              "paired_predictions": _paired(tables)}
    reader.verify()
    base = reader.root / BASE
    require_migrated(base)
    for path in (base.parent.parent, base.parent, base):
        if path.exists() or path.is_symlink():
            if path.is_symlink() or not path.is_dir() or not path.resolve().is_relative_to(reader.root):
                raise ValueError("Unsafe diagnostic destination")
            if getattr(path.lstat(), "st_file_attributes", 0) & 0x400:
                raise ValueError("Linked diagnostic destination")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    from lithiumscope.model_1.fine_tuning.pipeline import _safe_directory
    output = artifact(base, "diagnosis", f"diagnosis_{stamp}_{uuid4().hex[:8]}")
    _safe_directory(output.parent, reader.root)
    output.mkdir(parents=True, exist_ok=False)
    for name, table in sheets.items():
        write_table(output / f"{name}.csv", table)
    export_workbook(output / "diagnosis_report.xlsx", sheets, include_index=True)
    reader.verify()
    write_json(output / "manifest.json", {
        "schema_version": 1, "state": "complete", "source_run": run_id,
        "source_commit": record["runtime"]["git_commit"],
        "scope": "posthoc_descriptive_outer_oof_not_independent_holdout",
        "fits": 0, "partition_changed": False, "promotion": False,
        "inputs": reader.hashes,
        "outputs": {path.name: file_sha256(path) for path in sorted(output.iterdir())},
    })
    return output


if __name__ == "__main__":
    import argparse
    from lithiumscope.core.paths import PROJECT_ROOT

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    print(f"Diagnóstico: {run_diagnosis(Path(PROJECT_ROOT), args.run_id)}")
