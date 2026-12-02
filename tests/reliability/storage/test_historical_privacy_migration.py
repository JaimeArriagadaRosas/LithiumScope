import csv
import json

from lithiumscope.core.reproducibility.hashing import file_sha256
from scripts.maintenance.recovery.sanitize_historical_evidence import migrate


def test_migration_stages_only_explicit_known_root(tmp_path):
    source = tmp_path / "logs" / "old.json"
    source.parent.mkdir()
    source.write_text(json.dumps({"path": "D:/Old/Clone/results/run.json"}))
    digest = file_sha256(source)
    inventory = tmp_path / "selected.csv"
    with inventory.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["path", "sha256", "hash_state"])
        writer.writeheader()
        writer.writerow({"path": "logs/old.json", "sha256": digest, "hash_state": "verified"})
    directory, report = migrate(tmp_path, inventory, ["D:/Old/Clone"])
    assert directory is None and report["files"][0]["state"] == "preview_derivative"
    directory, report = migrate(tmp_path, inventory, ["D:/Old/Clone"], apply=True)
    copy = directory / "copies/logs/old.json"
    assert file_sha256(source) == digest
    assert json.loads(copy.read_text())["path"] == "<PROJECT_ROOT>/results/run.json"
    assert report["files"][0]["copy_sha256"] == file_sha256(copy)
    assert report["publication_authorized"] is False
