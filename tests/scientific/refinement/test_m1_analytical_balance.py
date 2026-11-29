import pytest

from lithiumscope.datasets.validation.contracts import MAJOR_OXIDES
from lithiumscope.datasets.validation.chemistry.analytical_balance import compare_reported_balance


def evaluate(old, primary, **kwargs):
    return compare_reported_balance(old, primary, lower=94, upper=102, tolerance=.01,
                                    **{"identity_verified": True, "basis_verified": True, **kwargs})


def fixture():
    primary = dict.fromkeys(MAJOR_OXIDES, 9.)
    primary.update(LOI=9., Total=99.)
    old = {name: primary[name] for name in MAJOR_OXIDES}
    old["SUM (no water)"] = 90.
    return old, primary


def test_reported_inclusive_total_is_not_automatic_admission():
    old, primary = fixture()
    result = evaluate(old, primary)
    assert result["state"] == "reconciled_reported_balance"
    assert not result["historical_pass"]
    assert result["reported_total_in_bounds"]
    assert result["requires_qc_policy_review"]
    assert not result["training_admission_authorized"]
    assert old["SUM (no water)"] == 90


def test_censored_component_is_not_measured_zero():
    old, primary = fixture()
    primary.update(MgO="b.d.l.", LOI=18.)
    old.update(MgO=0., **{"SUM (no water)": 81.})
    result = evaluate(old, primary)
    assert result["state"] == "reported_balance_with_unquantified_components"
    assert result["primary_censored_components"] == ["MgO"]
    assert result["historical_zero_for_censored"] == ["MgO"]
    assert not result["training_admission_authorized"]


@pytest.mark.parametrize("change", ["missing", "mismatch", "bad_total", "identity", "basis"])
def test_conflicts_require_review(change):
    old, primary = fixture()
    kwargs = {}
    if change == "missing":
        primary["MgO"] = None
    elif change == "mismatch":
        old["Fe2O3"] = 8.
    elif change == "bad_total":
        primary["Total"] = 100.
    elif change == "identity":
        kwargs["identity_verified"] = False
    else:
        kwargs["basis_verified"] = False
    result = evaluate(old, primary, **kwargs)
    assert result["state"] == "review_required"
    assert result["issues"]
    assert not result["training_admission_authorized"]


def _method_table():
    import pandas as pd
    rows = [["", "", "", ""] for _ in range(6)]
    rows[4] = ["METHOD CODE", "PARAMETER", "", "TECHNIQUE"]
    rows.extend([[1, name, "", "XRF"] for name in MAJOR_OXIDES])
    rows.extend([[2, "LOI", "", "IGN"], [8, "Total", "", "CALC"],
                 [3, "Li", "", "ICP-MS "]])
    return pd.DataFrame(rows)


def test_primary_methods_with_blank_separator():
    from lithiumscope.model_1.diagnostics.primary_qc import validate_primary_methods

    validate_primary_methods(_method_table())


@pytest.mark.parametrize("conflict", ["wrong_technique", "duplicate_method", "duplicate_header"])
def test_primary_methods_reject_invalid_or_ambiguous_metadata(conflict):
    import pandas as pd
    from lithiumscope.model_1.diagnostics.primary_qc import validate_primary_methods

    methods = _method_table()
    if conflict == "wrong_technique":
        methods.iloc[6, 3] = "ICP-MS"
    elif conflict == "duplicate_method":
        methods = pd.concat([methods, methods.iloc[[6]]], ignore_index=True)
    else:
        methods.iloc[4, 2] = "TECHNIQUE"
    expected = ("Missing or ambiguous primary method headers" if conflict == "duplicate_header"
                else "Primary method metadata mismatch: SiO2")
    with pytest.raises(ValueError, match=f"^{expected}$"):
        validate_primary_methods(methods)
