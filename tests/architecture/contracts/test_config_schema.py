import pytest

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.configuration.schema import ConfigurationSchemaError, validate_config


def test_repository_configs_use_current_schema():
    assert load_config("app")["schema_version"] == 1
    assert load_config("model_1")["schema_version"] == 1
    assert load_config("model_2")["schema_version"] == 1
    assert load_config("logging")["schema_version"] == 1


def test_old_config_schema_is_rejected():
    with pytest.raises(ConfigurationSchemaError):
        validate_config("model_1", {"schema_version": 0})


def test_split_model_configs_have_disjoint_sections_and_no_flat_live_copies():
    from lithiumscope.core.configuration.layout import CONFIG_GROUPS, CONFIG_SECTIONS
    from lithiumscope.core.paths import CONFIG_DIR
    from lithiumscope.core.configuration.loading import read_config
    for group in ("model_1", "model_2", "model_1_fine_tuning", "model_2_fine_tuning"):
        expected = {"schema_version": 1}
        for relative in CONFIG_GROUPS[group]:
            part = read_config(CONFIG_DIR / relative, sections=CONFIG_SECTIONS[relative])
            del part["schema_version"]
            assert not set(part).intersection(expected)
            expected.update(part)
        assert expected == load_config(group)
        assert not (CONFIG_DIR / f"{group}.yaml").exists()
    assert set(load_config("prediction")) == {"schema_version", "interpretation"}
    assert set(load_config("demonstration")) == {"schema_version", "demonstration"}


def test_misplaced_section_rejected(tmp_path):
    from lithiumscope.core.configuration.loading import read_config
    path = tmp_path / "data.yaml"
    path.write_text("schema_version: 1\ndata: {}\noptimization: {}\n", encoding="utf-8")
    with pytest.raises(ConfigurationSchemaError, match="misplaced"):
        read_config(path, sections=("data",))
