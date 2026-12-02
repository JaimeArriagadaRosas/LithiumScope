"""Check retired module paths and the shared harmonization contract."""
from importlib import import_module
import json
from pathlib import Path

import pandas as pd
import pytest


@pytest.mark.parametrize("suffix,new", [
  [
    "georoc_normalizer",
    "lithiumscope.datasets.adapters.georoc.normalization"
  ],
  [
    "georoc_material_filter",
    "lithiumscope.datasets.adapters.georoc.material"
  ],
  [
    "georoc_material_parser",
    "lithiumscope.datasets.adapters.georoc.material"
  ],
  [
    "georoc_raw_reader",
    "lithiumscope.datasets.readers.georoc_raw_reader"
  ],
  [
    "georoc_schema_profile",
    "lithiumscope.datasets.validation.georoc.schema_profile"
  ],
  [
    "georoc_dataset_health",
    "lithiumscope.datasets.validation.georoc.dataset_health"
  ],
  [
    "georoc_postprocess",
    "lithiumscope.datasets.adapters.georoc.postprocessing"
  ],
  [
    "georoc_download_finalize",
    "lithiumscope.tools.acquisition.georoc.download_finalize"
  ],
  [
    "georoc_source_checkpoint",
    "lithiumscope.tools.acquisition.georoc.source_checkpoint"
  ]
])
def test_retired_georoc_modules(suffix, new):
    # Negative import contract, not a production reference to the retired path.
    old = "lithiumscope.tools.georoc.processing." + suffix
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    catalog = json.loads((root / "src/lithiumscope/tools/inspection/catalogs/module-relocation.json").read_text(encoding="utf-8"))
    assert catalog[old] == new
    assert import_module(new).__name__ == new
    with pytest.raises(ModuleNotFoundError):
        import_module(old)


def test_harmonization_public_api():
    from lithiumscope.datasets.harmonization import canonicalize_coordinates

    result = canonicalize_coordinates(pd.DataFrame({"longitude": [-70.0], "latitude": [-23.0]}))
    assert result.loc[0, "Longitude"] == -70.0
    assert result.loc[0, "Latitude"] == -23.0


def test_shared_name_normalization():
    from lithiumscope.datasets.adapters.georoc.normalization import norm
    from lithiumscope.tools.acquisition.georoc.georoc_query_html import norm as acquisition

    assert acquisition is norm
    assert norm("Li (ppm)") == "LIPPM"
