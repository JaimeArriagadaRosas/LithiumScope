"""Release views must preserve sealed preparation and exact recoverable tables."""
import json
from hashlib import sha256
from zipfile import ZipFile

from lithiumscope.results.packaging.release.archive import collect, restore_check
from lithiumscope.results.packaging.release.preparation_views import BOOK, CATALOG


def test_preparation_release_view_does_not_mutate_sealed_sources(tmp_path):
    folder = tmp_path / "results/model_2/data_preparation/targeted/preparation_test"
    folder.mkdir(parents=True)
    originals = {name: b"sample_id,value\r\n0001,0.123456789012345678\r\n"
                 for name in ("acquisition_review.csv", "historical_recovery.csv",
                              "outer_spatial_summary.csv", "quality.csv")}
    for name, raw in originals.items():
        (folder / name).write_bytes(raw)
    manifest = folder / "manifest.json"
    manifest.write_text(json.dumps({"artifacts": {k: sha256(v).hexdigest() for k, v in originals.items()}}))
    before = {p.name: p.read_bytes() for p in folder.iterdir()}
    sources = {p.relative_to(tmp_path).as_posix(): "model_2/01_data/preparation_test/" + p.name
               for p in folder.iterdir()}
    path = tmp_path / "release.zip"
    with ZipFile(path, "w") as archive:
        entries = collect(tmp_path, sources, archive, {})
    assert {p.name: p.read_bytes() for p in folder.iterdir()} == before
    assert {r["source_path"].rsplit("/", 1)[1] for r in entries} == {
        "manifest.json", "quality.csv", BOOK, CATALOG}
    assert restore_check(path, entries)["preparation_tables_verified"] == 3
