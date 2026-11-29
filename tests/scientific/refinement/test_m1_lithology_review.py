import pandas as pd
import pytest

from lithiumscope.model_1.preparation.category_cleaning import clean_categories
from lithiumscope.model_1.preparation.rock_taxonomy import ROCK_POLICY, classify_reported_rock


@pytest.mark.parametrize("label,expected", [
    ("MONZODIORITE", "plutonic"), ("TRACHYDACITE", "volcanic"),
    ("BASALTIC-TRACHYANDESITE", "volcanic"), ("META-ARKOSE", "metamorphic"),
    ("ECLOGITE", "metamorphic"), ("LAPILLI-TUFF", "pyroclastic"),
    ("Tuffaceous mudstone", "volcaniclastic"), ("PUMICE", "volcanic_fragmental"),
    ("GREISEN", "altered"), ("PYROXENITE, OLIVINE-HORNBLENDE", "ultramafic"),
    ("VOLCANIC BRECCIA", "volcaniclastic"), ("BRECCIA", "other"),
    ("not given", "unknown"), (None, "unknown"), ("granite or basalt", "other"),
])
def test_reported_lithology_exact_mapping(label, expected):
    assert classify_reported_rock(label)[0] == expected


def test_explicit_opt_in_preserves_historical_rules_and_other_fields():
    raw = pd.DataFrame({"Rock_type": ["MONZODIORITE", "TRACHYDACITE", None],
                        "Sample_type": ["WR", "WR", "WR"], "SiO2": [60., 61., 62.]})
    old = clean_categories(raw, "common", version=2)
    new = clean_categories(raw, "common", version=2, rock_policy=ROCK_POLICY)
    assert old.Rock_type.tolist() == ["other", "other", "unknown"]
    assert new.Rock_type.tolist() == ["plutonic", "volcanic", "unknown"]
    pd.testing.assert_frame_equal(old.drop(columns="Rock_type"), new.drop(columns="Rock_type"))
    assert raw.Rock_type.iloc[0] == "MONZODIORITE"


@pytest.mark.parametrize("version,policy", [(1, ROCK_POLICY), (2, "unknown_policy")])
def test_incompatible_policy_rejected(version, policy):
    with pytest.raises(ValueError, match="rock policy"):
        clean_categories(pd.DataFrame({"Rock_type": ["TUFF"]}), "common", version=version, rock_policy=policy)
