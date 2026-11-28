import json
from zipfile import ZipFile

import pytest

from lithiumscope.core.hashing import file_sha256
from scripts.package_recovered_history import package, verify_archive
from scripts.restore_scientific_evidence import restore


def make_map(root):
    source = root / "results/model_1/runs/old/tables/oof.csv"
    source.parent.mkdir(parents=True)
    source.write_bytes(b"a,b\n1,2\n")
    mapping = {"old.csv": {"destination": source.relative_to(root).as_posix(),
                           "sha256": file_sha256(source)}}
    path = root / "docs/restore_map.json"
    path.parent.mkdir()
    path.write_text(json.dumps(mapping), encoding="utf-8")
    return source, mapping


def test_archive_is_verified_and_restore_compatible(tmp_path):
    source, mapping = make_map(tmp_path)
    archive, plan = package(tmp_path, map_relative="docs/restore_map.json")
    assert archive is None and plan["file_count"] == 1
    assert not (tmp_path / "results/packaging").exists()
    archive, plan = package(tmp_path, map_relative="docs/restore_map.json", apply=True, private_backup=True)
    verify_archive(archive, mapping, plan)
    assert source.exists()
    assert package(tmp_path, map_relative="docs/restore_map.json", apply=True, private_backup=True)[0] == archive
    restored = tmp_path / "restored"
    restored.mkdir()
    assert restore(archive, restored, mapping=mapping, apply=True)[0]["state"] == "restored"
    assert (restored / mapping["old.csv"]["destination"]).read_bytes() == source.read_bytes()
    with ZipFile(archive, "a") as bundle:
        bundle.writestr("unexpected.txt", "tampered")
    with pytest.raises(ValueError, match="membership"):
        verify_archive(archive, mapping, plan)


def test_changed_source_blocks_archive(tmp_path):
    source, _ = make_map(tmp_path)
    source.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed"):
        package(tmp_path, map_relative="docs/restore_map.json", apply=True, private_backup=True)
    assert not (tmp_path / "results/packaging").exists()


def test_raw_archive_requires_explicit_private_backup(tmp_path):
    make_map(tmp_path)
    with pytest.raises(ValueError, match="portability"):
        package(tmp_path, map_relative="docs/restore_map.json", apply=True)
    assert not (tmp_path / "results/packaging").exists()
