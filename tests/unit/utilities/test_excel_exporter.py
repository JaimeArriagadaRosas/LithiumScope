import pandas as pd
from lithiumscope.results.excel_exporter import export_workbook


def test_excel_exporter_creates_workbook(tmp_path):
    path = tmp_path / "results.xlsx"
    export_workbook(path, {"ranking": pd.DataFrame({"model": ["A"], "rmse": [1.2]})})
    assert path.exists()
    assert path.stat().st_size > 0


def test_workbook_index_and_literal_values(tmp_path):
    from openpyxl import load_workbook

    path = tmp_path / "report.xlsx"
    export_workbook(path, {"folds": pd.DataFrame({"variant": ["rf", "svm"], "rmse": [1., 2.]}),
                           "text": pd.DataFrame({"sample": ["=1+1"]})}, include_index=True)
    with path.open("rb") as stream:
        book = load_workbook(stream)
        assert book.sheetnames == ["index", "folds", "text", "Diccionario"]
        assert book["index"]["C2"].value == 2
        assert book["folds"].freeze_panes == "A2"
        assert book["folds"].auto_filter.ref == "A1:B3"
        assert book["text"]["A2"].value == "=1+1"
        assert book["text"]["A2"].data_type == "s"
        book.close()


def test_export_rejects_collisions_without_overwriting(tmp_path):
    import pytest

    path = tmp_path / "report.xlsx"
    export_workbook(path, {"original": pd.DataFrame({"value": [1]})})
    before = path.read_bytes()
    with pytest.raises(ValueError, match="Duplicate"):
        export_workbook(path, {"A" * 31 + "1": pd.DataFrame(), "A" * 31 + "2": pd.DataFrame()})
    assert path.read_bytes() == before
    assert list(tmp_path.iterdir()) == [path]


def test_failed_sheet_write_preserves_previous_workbook(tmp_path, monkeypatch):
    import pytest

    path = tmp_path / "report.xlsx"
    export_workbook(path, {"original": pd.DataFrame({"value": [1]})})
    before = path.read_bytes()
    original = pd.DataFrame.to_excel

    def fail_second(self, *args, **kwargs):
        if kwargs.get("sheet_name") == "second":
            raise RuntimeError("failed write")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(pd.DataFrame, "to_excel", fail_second)
    with pytest.raises(RuntimeError, match="failed write"):
        export_workbook(path, {"first": pd.DataFrame({"value": [2]}),
                               "second": pd.DataFrame({"value": [3]})})
    assert path.read_bytes() == before
    assert list(tmp_path.iterdir()) == [path]


def test_m1_report_groups_variants_and_keeps_baseline_separate(monkeypatch):
    from types import SimpleNamespace
    from lithiumscope.model_1.evaluation.artifacts import competition_workbook_sheets
    from lithiumscope.model_1.evaluation import oof_evidence

    prepared = SimpleNamespace(frame=pd.DataFrame({"Li": [1., 2.]}),
                               audit=SimpleNamespace(to_frame=lambda: pd.DataFrame({"stage": ["prepare"]})))
    def result(algorithm):
        return SimpleNamespace(algorithm=algorithm, fold_table=pd.DataFrame({"fold": [1]}),
                               robustness_table=None, predictions=[1., 2.], outer_splits=[],
                               final_params={"depth": 3})
    monkeypatch.setattr(oof_evidence, "regression_oof_table",
                        lambda *args: pd.DataFrame({"row_position": [0, 1],
                                                    "Li_icpms_real": [1., 2.],
                                                    "Li_icpms_predicted": [1., 2.]}))
    ranking = pd.DataFrame({"algorithm": ["rf", "svm", "rejected"],
                            "status": ["ok", "ok", "failed"]})
    sheets = competition_workbook_sheets(prepared, ranking,
                {"rf": (result("rf"), prepared), "svm": (result("svm"), prepared),
                 "rejected": (result("svm"), prepared)},
                (None, pd.DataFrame({"fold": [1]}), pd.DataFrame({"baseline": ["mean"]})))
    assert sheets["predictions"]["variant_id"].tolist() == ["rf", "rf", "svm", "svm"]
    assert sheets["predictions"]["row_position"].tolist() == [0, 1, 0, 1]
    assert sheets["folds"]["base_algorithm"].tolist() == ["rf", "svm"]
    assert sheets["final_parameters"]["value_json"].tolist() == ["3", "3"]
    assert "baseline_oof" in sheets and "pred_rf" not in sheets
    assert sheets["ranking"].equals(ranking)


def test_csv_workbook_preserves_columns_identifiers_and_types(tmp_path):
    from openpyxl import load_workbook
    from lithiumscope.results.excel_exporter import export_csv_workbook
    source = tmp_path / "metrics.csv"
    source.write_text('sample_id,rmse,reason,mtime_ns\n0001,5.21,"texto, con coma",1777777777777777777\n0002,3.0,=1+1,1777777777777777778\n', encoding="utf-8")
    original = source.read_bytes()
    result = export_csv_workbook(tmp_path / "report.xlsx", [source])
    book = load_workbook(result)
    try:
        sheet = book["metrics"]
        assert [cell.value for cell in sheet[1]] == ["sample_id", "rmse", "reason", "mtime_ns"]
        assert sheet["A2"].value == "0001" and sheet["B2"].value == 5.21
        assert sheet["C2"].value == "texto, con coma"
        assert sheet["C3"].value == "=1+1" and sheet["C3"].data_type == "s"
        assert sheet["D2"].value == "1777777777777777777"
        assert sheet["A1"].font.bold and sheet.freeze_panes == "A2"
        assert sheet.auto_filter.ref == "A1:D3"
        assert "rmse" in [row[1].value for row in book["Diccionario"].iter_rows(min_row=2)]
    finally:
        book.close()
    assert source.read_bytes() == original


def test_malformed_csv_cannot_overwrite_workbook(tmp_path):
    import pytest
    from lithiumscope.results.excel_exporter import export_csv_workbook
    path = tmp_path / "report.xlsx"
    export_workbook(path, {"valid": pd.DataFrame({"value": [1]})})
    before = path.read_bytes()
    source = tmp_path / "bad.csv"
    source.write_text("a,b\\n1,2,3\\n".replace("\\n", "\n"), encoding="utf-8")
    with pytest.raises(ValueError, match="Malformed CSV"):
        export_csv_workbook(path, [source])
    assert path.read_bytes() == before


def test_historical_export_is_separate_and_sealed(tmp_path):
    import importlib.util
    import json
    from pathlib import Path
    import pytest
    script = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file()) / "scripts/maintenance/recovery/export_historical_workbooks.py"
    spec = importlib.util.spec_from_file_location("history_excel_test", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    source = tmp_path / "run"
    source.mkdir()
    table = source / "ranking.csv"
    table.write_text("algorithm,rmse\nrf,5.2\n", encoding="utf-8")
    before = table.read_bytes()
    output = module.export_history(source, tmp_path / "view")
    assert output.is_file()
    record = json.loads((output.parent / "manifest.json").read_text())
    assert record["fits"] == 0 and record["originals_modified"] is False
    assert list(source.iterdir()) == [table] and table.read_bytes() == before
    with pytest.raises(ValueError):
        module.export_history(source, source / "bad")


def test_noncritical_csv_omission_is_visible(tmp_path):
    from openpyxl import load_workbook
    from lithiumscope.results.excel_exporter import export_csv_workbook
    source = tmp_path / "invalid.csv"
    source.write_text("a,b\n1,2,3\n", encoding="utf-8")
    path = export_csv_workbook(tmp_path / "report.xlsx", [source],
                               existing={"ranking": pd.DataFrame({"rmse": [5.]})}, strict=False)
    book = load_workbook(path)
    try:
        assert book["ranking"]["A2"].value == 5.
        assert book["Omisiones"]["A2"].value == "invalid.csv"
    finally:
        book.close()


def test_workbook_disambiguates_normalized_headers_without_losing_values(tmp_path):
    from openpyxl import load_workbook
    frame = pd.DataFrame([[1, 2, "0003", "0004", 5, 6]],
                         columns=["Li", "Li ", "Unnamed: 0", "", "Li__col_2", "Li"])
    original = frame.copy(deep=True)
    path = export_workbook(tmp_path / "report.xlsx", {"diagnostic": frame})
    book = load_workbook(path)
    try:
        sheet = book["diagnostic"]
        headers = [cell.value for cell in sheet[1]]
        assert len(headers) == len(set(headers)) == 6
        assert [cell.value for cell in sheet[2]] == [1, 2, "0003", "0004", 5, 6]
        dictionary = list(book["Diccionario"].values)
        origin = dictionary[0].index("columna_origen")
        position = dictionary[0].index("posicion_origen")
        assert [row[origin] or "" for row in dictionary[1:]] == list(frame.columns)
        assert [row[position] for row in dictionary[1:]] == list(range(1, 7))
    finally:
        book.close()
    pd.testing.assert_frame_equal(frame, original)
