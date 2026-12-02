"""B11 audit comparison contracts; no estimator training."""
import pandas as pd
import pytest

from lithiumscope.model_1.diagnostics.data_lifecycle import changed_columns, same_frame


def test_paired_matrix_identifies_only_changed_predictors():
    frozen = pd.DataFrame({"Rock_type": ["unknown", "volcanic"], "SiO2": [60., None]}, index=[1, 4])
    candidate = frozen.copy()
    candidate.loc[1, "Rock_type"] = "pyroclastic"
    assert changed_columns(frozen, candidate) == ["Rock_type"]
    candidate.loc[4, "SiO2"] = 0.
    assert changed_columns(frozen, candidate) == ["Rock_type", "SiO2"]


def test_pairing_rejects_reordered_or_renamed_rows():
    frame = pd.DataFrame({"SiO2": [60., 61.]}, index=[1, 4])
    with pytest.raises(ValueError, match="align"):
        changed_columns(frame, frame.iloc[::-1])
    with pytest.raises(ValueError, match="align"):
        changed_columns(frame, frame.rename(columns={"SiO2": "Fe2O3"}))


def test_missingness_is_not_equivalent_to_zero():
    assert not same_frame(pd.DataFrame({"x": [None]}), pd.DataFrame({"x": [0.]}))
