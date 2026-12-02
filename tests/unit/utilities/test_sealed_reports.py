"""Exact logical evidence contracts for thematic fine-tuning reports."""
from hashlib import sha256
import json

import pandas as pd
import pytest
from openpyxl import load_workbook

from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
from lithiumscope.results.organization.sealed_reports import (
    compact_report, logical_report_csv, publish_report_tables, verify_report_catalog,
)


def test_historical_report_retains_sealed_workbook_and_manifest(tmp_path):
    folder = tmp_path / "results/model_1/fine_tuning/diagnostics/diagnosis_test"
    folder.mkdir(parents=True)
    raw = b"sample_id,rmse,value\r\n0001,0.123456789012345678,=1+1\r\n"
    source = folder / "ranking.csv"
    source.write_bytes(raw)
    old_report = folder / "diagnosis_report.xlsx"
    old_report.write_bytes(b"sealed original report")
    outputs = {p.name: sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()}
    manifest = folder / "manifest.json"
    manifest.write_text(json.dumps({"outputs": outputs}), encoding="utf-8")
    original = manifest.read_bytes()
    catalog = compact_report(folder, outputs, "diagnosis", historical=True)
    assert manifest.read_bytes() == original
    assert old_report.read_bytes() == b"sealed original report"
    assert not source.exists()
    assert logical_report_csv(source) == raw
    reader = Reader(tmp_path)
    assert reader.checked(source, outputs[source.name]).read_bytes() == raw
    reader.verify()
    record = catalog["tables"]["ranking.csv"]
    book = load_workbook(folder / record["workbook"])
    assert book[record["sheet"]]["A2"].value == "0001"
    assert book[record["sheet"]]["C2"].data_type == "s"
    book.close()
    assert verify_report_catalog(folder) == catalog
    (folder / record["workbook"]).write_bytes(b"invalid")
    with pytest.raises(ValueError, match="workbook differs"):
        reader.checked(source, outputs[source.name])


def test_future_producer_creates_thematic_reports_and_keeps_technical_csv(tmp_path):
    sheets = {"ranking": pd.DataFrame({"algorithm": ["rf"], "rmse": [2.5]}),
              "robustness_summary": pd.DataFrame({"score": [0.25]}),
              "fold_parameters": pd.DataFrame({"fold": [1], "parameter": ["max_depth"], "value": [3]}),
              "predictions": pd.DataFrame({"truth": [0.123456789012345678]})}
    outputs, storage = publish_report_tables(tmp_path, sheets, "spatial")
    (tmp_path / "manifest.json").write_text(json.dumps({"outputs": outputs, **storage}), encoding="utf-8")
    assert set(outputs) == {name + ".csv" for name in sheets} | {"fine_tuning_report.xlsx"}
    assert (tmp_path / "predictions.csv").is_file()
    assert not (tmp_path / "ranking.csv").exists()
    assert not (tmp_path / "robustness_summary.csv").exists()
    catalog = verify_report_catalog(tmp_path)
    assert set(catalog["workbooks"]) == {"fine_tuning_report.xlsx", "robustness_analysis.xlsx", "parameter_analysis.xlsx"}
    reader = Reader(tmp_path)
    for name, digest in outputs.items():
        reader.checked(tmp_path / name, digest)
    reader.verify()
    assert reader.csv(tmp_path / "ranking.csv").rmse.tolist() == [2.5]
    (tmp_path / "report_tables.json").write_text("{}", encoding="utf-8")
    with pytest.raises((ValueError, KeyError)):
        verify_report_catalog(tmp_path)
