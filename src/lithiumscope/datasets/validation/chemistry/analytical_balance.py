"""Research-only reconciliation of reported analytical balance and censoring.

A reported inclusive total is not interchangeable with an anhydrous sum.
No imputation, normalization, QC override, or training admission is performed.
"""
from __future__ import annotations

import math
from lithiumscope.datasets.validation.contracts import MAJOR_OXIDES


def _finite(value):
    try:
        result = float(value)
    except (ValueError, TypeError):
        return None
    return result if math.isfinite(result) else None


def compare_reported_balance(historical, primary, *, lower, upper, tolerance,
                             basis_verified=False, identity_verified=False):
    """Return evidence, not an admission mask.

    Primary convention must be documented independently of a numerical sum.
    Recognize the source's explicit b.d.l. token without guessing its limit.
    Tolerance is absolute wt% reconciliation, not analytical uncertainty.
    """
    if not all(math.isfinite(v) for v in (lower, upper, tolerance)):
        raise ValueError("Nonfinite balance policy")
    if not 0 < lower < upper or not 0 < tolerance <= 0.05:
        raise ValueError("Invalid balance reconciliation policy")
    differences, censored, historical_zero, issues = {}, [], [], []
    measured = []
    for name in MAJOR_OXIDES:
        raw = primary.get(name)
        old = _finite(historical.get(name))
        if isinstance(raw, str) and raw.strip().casefold() in {"b.d.l.", "bdl", "below detection limit"}:
            censored.append(name)
            if old == 0:
                historical_zero.append(name)
            elif old is not None:
                issues.append(f"{name}:censored_primary_numeric_historical")
            continue
        new = _finite(raw)
        if new is None or not 0 <= new <= 100:
            issues.append(f"{name}:missing_or_invalid_primary")
            continue
        measured.append(new)
        if old is None or not 0 <= old <= 100:
            issues.append(f"{name}:missing_or_invalid_historical")
            continue
        differences[name] = old - new
        if abs(old - new) > tolerance:
            issues.append(f"{name}:component_disagreement")
    loi, total = _finite(primary.get("LOI")), _finite(primary.get("Total"))
    dry = _finite(historical.get("SUM (no water)"))
    reported_sum = sum(measured)
    closure_delta = None
    dry_delta = None
    if loi is None or not 0 <= loi <= 100 or total is None or total <= 0:
        issues.append("missing_or_invalid_reported_balance")
    else:
        closure_delta = reported_sum + loi - total
        if abs(closure_delta) > tolerance:
            issues.append("reported_total_disagreement")
    if dry is None:
        issues.append("missing_historical_balance")
    else:
        dry_delta = dry - reported_sum
        if abs(dry_delta) > tolerance:
            issues.append("historical_sum_disagreement")
    if not identity_verified:
        issues.append("identity_not_verified")
    if not basis_verified:
        issues.append("analytical_basis_not_verified")
    historical_pass = dry is not None and lower <= dry <= upper
    reported_pass = total is not None and lower <= total <= upper
    if issues:
        status = "review_required"
    elif not reported_pass:
        status = "reported_total_outside_bounds"
    elif censored:
        status = "reported_balance_with_unquantified_components"
    else:
        status = "reconciled_reported_balance"
    return {
        "state": status, "historical_sum": dry, "reported_loi": loi,
        "reported_total": total, "sum_quantified_primary_oxides": reported_sum,
        "reported_closure_difference": closure_delta, "historical_sum_difference": dry_delta,
        "component_differences": differences, "primary_censored_components": censored,
        "historical_zero_for_censored": historical_zero, "issues": issues,
        "historical_pass": historical_pass, "reported_total_in_bounds": reported_pass,
        "requires_qc_policy_review": not historical_pass and reported_pass,
        "training_admission_authorized": False,
    }
