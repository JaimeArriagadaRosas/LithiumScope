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
        assert book.sheetnames == ["index", "folds", "text"]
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
