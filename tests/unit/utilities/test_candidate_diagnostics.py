"""Exact reconstruction and grouping of candidate diagnostic tables."""
from zipfile import ZipFile

import pytest
from openpyxl import load_workbook

from lithiumscope.results.organization.candidate_diagnostics import (
    BOOK, compact_candidate_diagnostics, verify_candidate_diagnostics,
)
from lithiumscope.results.packaging.release.archive import collect, restore_check


def test_candidate_diagnostics_exact_reconstruction_and_archive(tmp_path):
    folder = tmp_path / "results/model_2/runs/training_fixture/tables"
    folder.mkdir(parents=True)
    values = {
        "reliability_rf.csv": b"bin,frequency,label\r\n1,0.123456789012345678,=1+1\r\n",
        "reliability_xgb.csv": b"bin,frequency,label\n2,0.25,0001\n",
    }
    for name, raw in values.items():
        (folder / name).write_bytes(raw)
    technical = folder / "oof_predictions_rf.csv"
    technical.write_bytes(b"sample_id,score\n0001,0.5\n")
    data = compact_candidate_diagnostics(folder)
    assert set(data["tables"]) == set(values)
    assert verify_candidate_diagnostics(folder, restore=True) == values
    assert all(not (folder / name).exists() for name in values)
    assert technical.is_file()
    wb = load_workbook(folder / BOOK)
    assert wb["reliability"]["A2"].value == "rf"
    assert wb["reliability"]["D2"].data_type == "s"
    assert wb["index"]["A2"].hyperlink
    wb.close()
    sources = {p.relative_to(tmp_path).as_posix(): p.relative_to(tmp_path).as_posix()
               for p in folder.iterdir()}
    target = tmp_path / "scientific.zip"
    with ZipFile(target, "w") as archive:
        entries = collect(tmp_path, sources, archive, {})
    assert restore_check(target, entries)["candidate_tables_verified"] == 2
    (folder / BOOK).write_bytes(b"tampered")
    with pytest.raises(ValueError, match="workbook differs"):
        verify_candidate_diagnostics(folder)


def test_protection_and_distinct_schemas_preserve_sources(tmp_path):
    values = {"reliability_rf.csv": "bin,value\\n1,0.2\\n",
              "reliability_xgb.csv": "bin,other\\n1,0.3\\n",
              "robustness_rf.csv": "fold,rmse\\n1,2.0\\n",
              "robustness_xgb.csv": "fold,rmse\\n1,1.0\\n"}
    for name, raw in values.items():
        (tmp_path / name).write_text(raw.replace(chr(92) + "n", chr(10)))
    assert compact_candidate_diagnostics(tmp_path, protected={"robustness_rf.csv"}) is None
    assert set(p.name for p in tmp_path.iterdir()) == set(values)
