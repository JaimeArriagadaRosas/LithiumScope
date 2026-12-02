from importlib import import_module
import pytest

@pytest.mark.parametrize("name", ["actions","diagnostics","download","download_links","export","html","log","models","payload","transfer"])
def test_georoc_query_uses_canonical_module(name):
    old="lithiumscope.tools.georoc.query.georoc_query_"+name
    new="lithiumscope.tools.acquisition.georoc.georoc_query_"+("download" if name == "download_links" else name)
    assert import_module(new).__name__ == new
    with pytest.raises(ModuleNotFoundError):
        import_module(old)


def test_raster_alias():
    assert callable(import_module("lithiumscope.tools.acquisition.sentinel2.http_tiles").extract_http_patch)
    from lithiumscope.tools.acquisition.sentinel2.pilot import read_asset_isolated
    from lithiumscope.tools.acquisition.sentinel2.isolated import read_asset_isolated as canonical
    assert read_asset_isolated is canonical
