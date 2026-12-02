"""Content and layout contracts for thematic evidence."""
import json
from hashlib import sha256

from openpyxl import load_workbook

from lithiumscope.results.eda_artifacts import verify_eda
from lithiumscope.results.organization.eda_tables import compact_eda_tables, restore_csv
from lithiumscope.results.organization.folder_review import review_folders
from lithiumscope.results.organization.thematic_exports import export_thematic


def test_descriptive_migration_preserves_old_manifest_and_csv_bytes(tmp_path):
    folder = tmp_path / "results" / "model_1" / "eda" / "runs" / "eda_fixture"
    tables = folder / "tables"
    tables.mkdir(parents=True)
    raw = b"sample_id,rows,value\r\n0001,2,0.123456789012345678\r\n0002,3,0.25\r\n"
    source = tables / "category_frequencies.csv"
    source.write_bytes(raw)
    technical = tables / "cohort_summary.csv"
    technical.write_text("rows\n2\n", encoding="utf-8")
    manifest = folder / "manifest.json"
    manifest.write_text(json.dumps({"state": "completed", "signature": "fixture",
        "artifacts": {f"tables/{p.name}": sha256(p.read_bytes()).hexdigest()
                      for p in (source, technical)}}), encoding="utf-8")
    original_manifest = manifest.read_bytes()
    assert verify_eda(folder, "fixture")
    catalog = compact_eda_tables(folder)
    assert not source.exists() and technical.exists()
    assert manifest.read_bytes() == original_manifest
    record = catalog["tables"]["tables/category_frequencies.csv"]
    assert restore_csv(folder / record["workbook"], record) == raw
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
    reader = Reader(tmp_path)
    assert reader.checked(source, sha256(raw).hexdigest()).read_bytes() == raw
    reader.verify()
    book = load_workbook(folder / record["workbook"])
    sheet = book[record["sheet"]]
    assert sheet["A2"].value == "0001" and sheet["B2"].value == 2
    assert sheet["C2"].value == "0.123456789012345678"
    assert sheet["C3"].value == .25
    assert sheet.freeze_panes == "A2"
    assert book["index"]["A2"].hyperlink
    book.close()
    assert verify_eda(folder, "fixture")
    assert compact_eda_tables(folder) == catalog
    (folder / record["workbook"]).write_bytes(b"tampered")
    assert not verify_eda(folder, "fixture")


def test_themes_merge_homogeneous_variants_and_link_sources(tmp_path):
    paths = []
    for variant, value in (("xgb", 2.1), ("rf", 3.2)):
        path = tmp_path / f"fold_metrics_{variant}.csv"
        path.write_text(f"fold,rmse\n1,{value}\n", encoding="utf-8")
        paths.append(path)
    prediction = tmp_path / "oof_predictions_xgb.csv"
    prediction.write_text("sample_id,prediction\n0001,4.2\n", encoding="utf-8")
    paths.append(prediction)
    books = export_thematic(tmp_path / "exports", paths, scope="training")
    assert {p.name for p in books} == {"competition.xlsx", "predictions.xlsx"}
    book = load_workbook(tmp_path / "exports/competition.xlsx")
    rows = list(book["fold_metrics"].values)
    assert rows[0] == ("_source_variant", "_source_file", "fold", "rmse")
    assert [r[0] for r in rows[1:]] == ["rf", "xgb"]
    assert book["index"]["A2"].hyperlink
    assert len(list(book["Sources"].values)) == 3
    book.close()
    assert all(p.exists() for p in paths)


def test_review_counts_direct_files_and_is_nonblocking(tmp_path):
    folder = tmp_path / "model_1" / "runs" / "run" / "tables"
    folder.mkdir(parents=True)
    for i in range(11):
        (folder / f"{i}.csv").write_text("a\n1\n")
    (folder / "nested").mkdir()
    findings = review_folders(tmp_path)
    assert len(findings) == 1 and findings[0]["files"] == 11
    assert findings[0]["disposition"] == "review_not_error"


def test_incompatible_csv_is_retained(tmp_path):
    tables = tmp_path / "tables"
    tables.mkdir()
    path = tables / "category_frequencies.csv"
    path.write_bytes(b"sample_id,value\n0001,\"a\"\n")
    assert compact_eda_tables(tmp_path)["tables"] == {}
    assert path.exists()


def test_resource_plans_roundtrip_and_candidate_update(tmp_path):
    from lithiumscope.resources.plan_evidence import migrate_plans, record_plan, restore_original

    raw = b'{\r\n  "threads": 4\r\n}'
    (tmp_path / "resource_plan_a.json").write_bytes(raw)
    assert migrate_plans(tmp_path) == 1
    target = tmp_path / "resource_plans.json"
    assert restore_original(json.loads(target.read_bytes()), "a") == raw
    record_plan(target, {"threads": 2}, key="b")
    data = json.loads(target.read_bytes())
    assert data["plans"] == {"a": {"threads": 4}, "b": {"threads": 2}}
    assert restore_original(data, "a") == raw


def test_legacy_view_preserves_sheets(tmp_path):
    from openpyxl import Workbook
    from lithiumscope.results.organization.legacy_views import migrate_view

    source = tmp_path / "old.xlsx"
    book = Workbook()
    book.active.title = "fold_metrics_rf"
    book.active.append(["fold", "rmse"])
    book.active.append([1, 3.5])
    second = book.create_sheet("fold_metrics_xgb")
    second.append(["fold", "rmse"])
    second.append([1, 2.5])
    book.save(source)
    book.close()
    outputs = migrate_view(source, tmp_path / "new")
    assert [p.name for p in outputs] == ["competition.xlsx"]
    view = load_workbook(outputs[0])
    assert list(view["fold_metrics"].values)[1:] == [
        ("fold_metrics_rf", "rf", 1, 3.5), ("fold_metrics_xgb", "xgb", 1, 2.5)]
    assert view["index"]["A2"].hyperlink
    view.close()
    assert source.exists()


def test_release_restore_verifies_logical_eda_tables(tmp_path):
    from zipfile import ZipFile
    from lithiumscope.results.packaging.release.archive import collect, restore_check

    folder = tmp_path / "results" / "model_1" / "eda" / "runs" / "eda_fixture"
    tables = folder / "tables"
    tables.mkdir(parents=True)
    (tables / "category_frequencies.csv").write_bytes(b"category,rows\na,2\n")
    catalog = compact_eda_tables(folder)
    assert len(catalog["tables"]) == 1
    sources = {p.relative_to(tmp_path).as_posix(): p.relative_to(tmp_path).as_posix()
               for p in folder.rglob("*") if p.is_file()}
    target = tmp_path / "evidence.zip"
    with ZipFile(target, "w") as archive:
        entries = collect(tmp_path, sources, archive, {})
    assert restore_check(target, entries)["descriptive_tables_verified"] == 1


def test_topology_distinguishes_run_collections(tmp_path):
    from lithiumscope.results.organization.folder_review import review_topology
    root = tmp_path / "eda"
    run = root / "eda_20261202T120000_abcdef"
    run.mkdir(parents=True)
    (root / "index").mkdir()
    assert any(row["kind"] == "mixed_runs_and_responsibilities" for row in review_topology(tmp_path))
    (root / "runs").mkdir()
    run.rename(root / "runs" / run.name)
    assert not review_topology(tmp_path)


def test_run_paths_keep_historical_identity(tmp_path):
    import pytest
    from lithiumscope.results.organization.run_paths import eda_run, eda_runs, eda_directories
    root = eda_runs(tmp_path, "model_1")
    legacy = root.parent / "eda_20261202T120000_abcdef"
    legacy.mkdir(parents=True)
    assert eda_run(tmp_path, "model_1", legacy.name) == legacy
    root.mkdir()
    target = root / legacy.name
    legacy.rename(target)
    assert eda_directories(tmp_path, "model_1") == [target]
    legacy.mkdir()
    with pytest.raises(ValueError, match="Ambiguous"):
        eda_run(tmp_path, "model_1", legacy.name)


def test_checkpoint_and_treatment_paths_are_unambiguous(tmp_path):
    import pytest
    from lithiumscope.core.execution.checkpoint_paths import checkpoint_artifact
    from lithiumscope.model_2.preparation.targeted.treatment_paths import treatment_path
    filename = "optuna_fold_01.db"
    target = checkpoint_artifact(tmp_path, filename, create=True)
    assert target.parent.name == "fold_01"
    target.write_bytes(b"state")
    assert checkpoint_artifact(tmp_path, filename) == target
    (tmp_path / filename).write_bytes(b"legacy")
    with pytest.raises(ValueError, match="Ambiguous"):
        checkpoint_artifact(tmp_path, filename)
    legacy = "train_treatments/outer_1_inner_1/population_reference.npz"
    new = tmp_path / "train_treatments/outer_1_inner_1/population/reference.npz"
    new.parent.mkdir(parents=True)
    new.write_bytes(b"fixture")
    assert treatment_path(tmp_path, legacy) == new
    (tmp_path / legacy).write_bytes(b"duplicate")
    with pytest.raises(ValueError, match="Duplicate"):
        treatment_path(tmp_path, legacy)
