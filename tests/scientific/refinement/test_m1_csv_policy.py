import warnings

import pandas as pd
import pytest

from lithiumscope.core.exceptions import InputValidationError
from lithiumscope.datasets.readers.tabular import load_data
from lithiumscope.model_1.diagnostics.csv_policy_review import raw_profile
from lithiumscope.model_1.preparation.detection_limits import clean_detection_limits


def test_whole_file_preserves_censoring_and_missingness(tmp_path):
    path = tmp_path / "mixed.csv"
    # Wide enough to span pandas inference blocks, without depending on the warning.
    header = ["Sample", "Cs_icpms", *[f"f{i}" for i in range(128)]]
    suffix = ",1" * 128
    lines = [",".join(header), *[f"A{i},2.5{suffix}" for i in range(5000)],
             f"B,<3{suffix}", f"C,{suffix}"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        frame = load_data(path, csv_policy="whole_file_v1", quiet=True)
    assert not any(issubclass(w.category, pd.errors.DtypeWarning) for w in caught)
    assert frame.attrs["tabular_source"]["csv_policy"] == "whole_file_v1"
    assert frame.Cs_icpms.iloc[-2] == "<3"
    assert pd.isna(frame.Cs_icpms.iloc[-1])
    evidence = []
    cleaned = clean_detection_limits(frame, columns=["Cs_icpms"], version=2, evidence=evidence)
    assert float(cleaned.Cs_icpms.iloc[0]) == 2.5
    assert float(cleaned.Cs_icpms.iloc[-2]) == 1.5
    assert len(evidence) == 1 and evidence[0]["original"] == "<3"


def test_default_unchanged_and_invalid_policy_rejected(tmp_path):
    path = tmp_path / "simple.csv"
    path.write_text("Sample,Li_icpms\nA,10\n", encoding="utf-8")
    pd.testing.assert_frame_equal(load_data(path), load_data(path, csv_policy="legacy_chunked"))
    with pytest.raises(InputValidationError, match="Unknown CSV reading policy"):
        load_data(path, csv_policy="invalid")


def test_profile_distinguishes_type_from_missingness():
    old = pd.DataFrame({"x": pd.Series([1.0, None, "<3"], dtype=object)})
    new = pd.DataFrame({"x": pd.Series(["1.0", None, "<3"], dtype=object)})
    row = raw_profile(old, new)[0]
    assert row["nonmissing_cell_type_changes"] == 1
    assert row["nonmissing_text_representation_changes"] == 0
    assert row["missingness_changes"] == 0
    new.loc[1, "x"] = "0"
    assert raw_profile(old, new)[0]["missingness_changes"] == 1
