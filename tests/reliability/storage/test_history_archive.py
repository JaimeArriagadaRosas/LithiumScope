import json
from zipfile import ZipFile

import pytest

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.history.historical_portability import prepare_history
from lithiumscope.results.packaging.history.history_reconciliation import reconcile_history
from lithiumscope.results.packaging.history.history_archive import finalize_history


def put(root, relative, content):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content), encoding="utf-8")
    return {"path": relative, "sha256": file_sha256(path)}


def stages(root):
    child = put(root, "results/model_1/runs/old/tables/child.json", {"hostname": "machine", "rmse": 1.2})
    outside = put(root, "data/raw/external.json", {"source": "historical"})
    owner = put(root, "results/model_1/runs/old/run.json", {
        "outputs": {"tables/child.json": child["sha256"]},
        "source_path": outside["path"], "source_sha256": outside["sha256"]})
    rows = [owner, child]
    stage, _ = prepare_history(root, rows, map_digest="a"*64, apply=True)
    organized, _ = reconcile_history(root, stage, rows, map_digest="a"*64, apply=True)
    return rows, stage, organized, outside


def test_historical_zip_restores_selected_payload_and_declares_external(tmp_path):
    rows, stage, organized, outside = stages(tmp_path)
    archive, manifest, verification = finalize_history(tmp_path, stage, organized, rows, map_digest="a"*64)
    assert archive is None and verification["restoration_verified"]
    assert verification["internal_hash_links_verified"] == 1
    assert manifest["external_dependencies"][0]["path"] == outside["path"]
    archive, manifest, _ = finalize_history(tmp_path, stage, organized, rows, map_digest="a"*64, apply=True)
    assert archive.is_file()
    with ZipFile(archive) as bundle:
        assert set(bundle.namelist()) == {r["archive_path"] for r in manifest["files"]} | {
            "manifest.json", "organization_report.json", "verification.json"}
        assert b"machine" not in bundle.read("workspace/" + rows[1]["path"])
    for row in rows:
        assert file_sha256(tmp_path / row["path"]) == row["sha256"]
    assert finalize_history(tmp_path, stage, organized, rows, map_digest="a"*64, apply=True)[0] == archive


def test_changed_stage_or_external_prevents_archive(tmp_path):
    rows, stage, organized, outside = stages(tmp_path)
    (organized / "workspace" / rows[0]["path"]).write_text("changed")
    with pytest.raises(ValueError):
        finalize_history(tmp_path, stage, organized, rows, map_digest="a"*64, apply=True)
    assert not (tmp_path / "results/packaging/historical").exists()


def test_changed_external_prevents_archive(tmp_path):
    rows, stage, organized, outside = stages(tmp_path)
    (tmp_path / outside["path"]).write_text("changed")
    with pytest.raises(ValueError):
        finalize_history(tmp_path, stage, organized, rows, map_digest="a"*64, apply=True)
    assert not (tmp_path / "results/packaging/historical").exists()


def test_incomplete_existing_archive_is_not_overwritten(tmp_path):
    from lithiumscope.core.reproducibility import canonical_json_hash

    rows, stage, organized, _ = stages(tmp_path)
    _, manifest, _ = finalize_history(tmp_path, stage, organized, rows, map_digest="a"*64)
    directory = tmp_path / "results/packaging/historical" / ("portable_" + canonical_json_hash(manifest)[:20])
    directory.mkdir(parents=True)
    unfinished = directory / ".building_previous.zip"
    unfinished.write_bytes(b"interrupted")
    with pytest.raises(ValueError, match="Incomplete historical archive"):
        finalize_history(tmp_path, stage, organized, rows, map_digest="a"*64, apply=True)
    assert unfinished.read_bytes() == b"interrupted"
    assert not (directory / "development-history.zip").exists()
