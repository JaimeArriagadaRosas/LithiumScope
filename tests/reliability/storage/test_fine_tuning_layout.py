from pathlib import Path

import pytest

from lithiumscope.model_1.fine_tuning.storage_layout import (
    BASE, artifact, require_migrated, verified_digest,
)
from lithiumscope.results.organization.relocations import (
    FINE_TUNING_RELOCATIONS, canonical_reference,
)


def test_sealed_paths_resolve_without_manifest_changes():
    assert len(FINE_TUNING_RELOCATIONS) == 7
    for old, new in FINE_TUNING_RELOCATIONS.items():
        assert canonical_reference(old + "/manifest.json") == new + "/manifest.json"
        assert canonical_reference(new) == new
        assert verified_digest({old + "/manifest.json": "a"}, new + "/manifest.json",
                               canonical_reference) == "a"


def test_layout_rejects_unmigrated_campaign_and_invalid_identity(tmp_path):
    base = tmp_path / BASE
    old = base / "spatial_old"
    old.mkdir(parents=True)
    with pytest.raises(ValueError, match="Unmigrated"):
        require_migrated(base)
    target = artifact(base, "spatial", "spatial_old")
    target.parent.mkdir(parents=True)
    old.rename(target)
    require_migrated(base)
    assert target == base / Path("runs/spatial/spatial_old")
    with pytest.raises(ValueError, match="identity"):
        artifact(base, "spatial", "spatial_../escape")
