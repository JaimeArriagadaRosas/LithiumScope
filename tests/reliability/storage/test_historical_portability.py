import json

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.history.historical_portability import prepare_history


def source(root, relative, value):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")
    return {"path": relative, "sha256": file_sha256(path)}


def test_portable_json_and_clean_csv_preserve_original_identity(tmp_path):
    row = source(tmp_path, "results/model_1/runs/old/run.json", json.dumps({
        "source_path": "D:\\old\\LithiumScope\\data\\raw\\samples.csv",
        "hostname": "private-machine", "rmse": 1.2, "source_sha256": "a" * 64}))
    csv_row = source(tmp_path, "results/model_1/runs/old/tables/metrics.csv", "rmse,r2\n1.2,0.5\n")
    out, report = prepare_history(tmp_path, [row, csv_row], map_digest="b" * 64,
                                  old_roots=["D:/old/LithiumScope"], apply=True)
    assert report["counts"] == {"portable_derivative": 1, "unchanged_verified": 1}
    assert report["all_selected_text_screened"] and not report["package_authorized"]
    corrected = json.loads((out / "copies" / row["path"]).read_text(encoding="utf-8"))
    assert corrected == {"source_path": "data/raw/samples.csv", "hostname": None,
                         "rmse": 1.2, "source_sha256": "a" * 64}
    assert file_sha256(tmp_path / row["path"]) == row["sha256"]
    assert file_sha256(out / "copies" / csv_row["path"]) == csv_row["sha256"]
    assert report["files"][0]["references"] == {"data/raw/samples.csv": "missing"}


def test_unrecognized_path_or_secret_blocks_derivative(tmp_path):
    row = source(tmp_path, "results/old/run.json",
                 json.dumps({"source_path": "D:\\unknown\\data\\source.csv",
                             "api_key": "fakeSecretForRegression123"}))
    out, report = prepare_history(tmp_path, [row], map_digest="b" * 64, apply=True)
    assert report["counts"] == {"manual_privacy_review": 1}
    assert not report["all_selected_text_screened"]
    assert not (out / "copies").exists()
    assert file_sha256(tmp_path / row["path"]) == row["sha256"]
    assert "credential_field" in report["files"][0]["findings"]


def test_csv_path_columns_keep_scientific_values(tmp_path):
    row = source(tmp_path, "results/old/predictions.csv",
                 "source_path,actual,predicted\nD:/old/LithiumScope/data/raw/a.csv,10,9.12345\n")
    out, report = prepare_history(tmp_path, [row], map_digest="b" * 64,
                                  old_roots=["D:/old/LithiumScope"], apply=True)
    assert report["all_selected_text_screened"]
    text = (out / "copies" / row["path"]).read_text()
    assert "data/raw/a.csv,10,9.12345" in text
    assert file_sha256(tmp_path / row["path"]) == row["sha256"]


def test_unknown_absolute_structured_path_blocks_even_outside_known_privacy_roots(tmp_path):
    row = source(tmp_path, "results/model_1/runs/old/run.json",
                 json.dumps({"source_path": "/custom_storage/private/input.csv", "rmse": 1.25}))
    _, report = prepare_history(tmp_path, [row], map_digest="b"*64)
    assert report["counts"] == {"manual_privacy_review": 1}
    assert "unrecognized_absolute_path" in report["files"][0]["findings"]
