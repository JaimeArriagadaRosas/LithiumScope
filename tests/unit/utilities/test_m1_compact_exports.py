import pandas as pd
from types import SimpleNamespace

from lithiumscope.model_1.evaluation.artifacts import _upsert_table, competition_workbook_sources


def test_diagnostic_tables_are_idempotent(tmp_path):
    path = tmp_path / "diagnostic.csv"
    for variant, value in (("a", 1), ("b", 2), ("a", 3)):
        _upsert_table(path, pd.DataFrame({"variant_id": [variant], "value": [value]}), variant)
    frame = pd.read_csv(path).set_index("variant_id")
    assert frame.value.to_dict() == {"a": 3, "b": 2}


def test_workbook_does_not_repeat_primary_tables(tmp_path):
    for name in ("competition_ranking.csv", "fold_metrics_rf.csv", "oof_predictions_rf.csv",
                 "robustness.csv", "high_lithium_confusion.csv", "stage_sources.csv"):
        (tmp_path / name).touch()
    result = competition_workbook_sources(SimpleNamespace(tables=tmp_path, root=tmp_path))
    assert {p.name for p in result} == {"high_lithium_confusion.csv", "stage_sources.csv"}
