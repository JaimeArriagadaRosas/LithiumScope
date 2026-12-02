"""Recovery selection is explicit; archive creation is tested in test_history_archive."""
import json

import pytest

from lithiumscope.core.reproducibility.hashing import file_sha256
from scripts.maintenance.recovery import package_recovered_history as script


def make_map(root):
    source = root / "results/model_1/runs/old/tables/oof.csv"
    source.parent.mkdir(parents=True)
    source.write_bytes(b"a,b\n1,2\n")
    mapping = {"old.csv": {"destination": source.relative_to(root).as_posix(),
                           "sha256": file_sha256(source)}}
    path = root / "scripts/maintenance/recovery/restore_map.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(mapping), encoding="utf-8")
    return source, mapping


def test_recovery_map_selects_verified_sources_without_mutation(tmp_path):
    source, mapping = make_map(tmp_path)
    recovered, digest, rows = script._mapping(tmp_path, "scripts/maintenance/recovery/restore_map.json")
    assert recovered == mapping and len(rows) == 1
    assert digest == file_sha256(tmp_path / "scripts/maintenance/recovery/restore_map.json")
    assert rows[0]["sha256"] == file_sha256(source)
    assert not (tmp_path / "results/packaging").exists()


def test_changed_source_blocks_preparation(tmp_path):
    source, _ = make_map(tmp_path)
    source.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed"):
        script._mapping(tmp_path, "scripts/maintenance/recovery/restore_map.json")
    assert not (tmp_path / "results/packaging").exists()


def test_no_unverified_raw_archive_entrypoint():
    assert not hasattr(script, "package")
    assert not hasattr(script, "verify_archive")


def test_recovery_map_cannot_select_new_fine_tuning(tmp_path):
    source, mapping = make_map(tmp_path)
    target = tmp_path / "results/model_1/fine_tuning/new/oof.csv"
    target.parent.mkdir(parents=True)
    target.write_bytes(source.read_bytes())
    mapping["old.csv"]["destination"] = target.relative_to(tmp_path).as_posix()
    (tmp_path / "scripts/maintenance/recovery/restore_map.json").write_text(json.dumps(mapping), encoding="utf-8")
    with pytest.raises(ValueError, match="scope"):
        script._mapping(tmp_path, "scripts/maintenance/recovery/restore_map.json")
