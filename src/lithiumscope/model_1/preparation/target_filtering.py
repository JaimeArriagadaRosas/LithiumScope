from __future__ import annotations

import numpy as np
import pandas as pd

from lithiumscope.core.logging.session import get_logger
from lithiumscope.datasets.validation.chemistry.concentration import valid_concentration

logger = get_logger("model_1.target_filtering")


from lithiumscope.datasets.validation.tabular.schema import resolve_target as resolve_target


def filter_target(
    frame: pd.DataFrame,
    candidates: list[str],
    lower_quantile: float = 0.025,
    upper_quantile: float = 0.975,
    *,
    zero_policy: str = "retain",
) -> tuple[pd.DataFrame, str]:
    """Resolve Li and remove only invalid/missing targets.

    Quantiles are descriptive diagnostics only. They never decide which
    observations enter cross-validation.
    """
    target = resolve_target(frame, candidates)
    result = frame.copy()
    numeric, mask, audit = valid_concentration(result[target], zero_policy=zero_policy)
    exclusions = []
    for idx in result.index[~mask]:
        val = numeric.loc[idx]
        reason = "missing_or_unparseable" if pd.isna(val) else "nonfinite" if not np.isfinite(val) else "negative" if val < 0 else "zero_policy"
        exclusions.append({"row_index": str(idx), "column": target, "original": str(result.loc[idx, target]), "reason": reason})
    result[target] = numeric
    before = len(result)
    result = result.loc[mask].copy()
    result.attrs["target_validation"] = audit
    result.attrs["target_exclusions"] = exclusions
    logger.info("Physical target validation: %s", audit)
    low = float(result[target].quantile(lower_quantile))
    high = float(result[target].quantile(upper_quantile))

    logger.info(
        "Target preparation %s: initial=%d valid=%d diagnostic_q%.3f=%.4f "
        "diagnostic_q%.3f=%.4f trimmed=0",
        target,
        before,
        len(result),
        lower_quantile,
        low,
        upper_quantile,
        high,
    )
    return result, target


def trim_target_domain(frame, target, lower_quantile, upper_quantile):
    """Define the OASIS-like population before QC; not a fitted TEST filter."""
    if frame.empty or not 0 <= lower_quantile < upper_quantile <= 1:
        raise ValueError("Invalid target-domain population or quantiles")
    low, high = frame[target].quantile([lower_quantile, upper_quantile])
    if not np.isfinite([low, high]).all() or low >= high:
        raise ValueError("Invalid M1 target-domain bounds")
    keep = frame[target].between(low, high, inclusive="both")
    excluded = [{"row_index": str(i), "column": target, "original": str(frame.at[i, target]),
                 "reason": "outside_declared_target_domain"} for i in frame.index[~keep]]
    return frame.loc[keep].copy(), excluded, (float(low), float(high))


def remove_confirmed_duplicates(frame):
    """Exact payload duplicates only; unknown sample/source is not identity."""
    def known(values):
        return ~values.fillna("").astype(str).str.strip().str.casefold().isin(
            ["", "unknown", "none", "nan", "null", "na", "n/a", "-", "<na>"])
    if "source_dataset" not in frame:
        return frame, []
    sample = frame.get("source_sample", pd.Series("", index=frame.index))
    fallback = frame.get("Sample", pd.Series("", index=frame.index))
    identified = known(frame.source_dataset) & (known(sample) | known(fallback))
    duplicates = frame.loc[identified].duplicated(keep="first")
    removed = duplicates.index[duplicates]
    return frame.drop(index=removed), [
        {"row_index": str(i), "column": "source_sample", "original": str(sample.loc[i]),
         "reason": "confirmed_exact_duplicate"} for i in removed]
