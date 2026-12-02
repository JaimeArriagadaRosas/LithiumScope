"""Deterministic correlation filtering on a supplied training matrix."""
import pandas as pd


def correlation_columns(x, threshold=.98):
    corr = x.corr(method="spearman").abs()
    keep = []
    for name in x:
        if not any(pd.notna(corr.loc[name, prev]) and corr.loc[name, prev] >= threshold for prev in keep):
            keep.append(name)
    return keep
