"""Conservative group constraints from reported identities, never target values."""
from __future__ import annotations

import re

import pandas as pd

GROUPING_POLICY = "spatial_cross_source_name_v1"
_UNKNOWN = {"", "nan", "none", "unknown", "na", "n/a", "not given", "not reported", "null", "-"}


def _name(value, *, georoc=False):
    if pd.isna(value):
        return ""
    value = str(value).strip()
    if georoc:
        value = value.removeprefix("s ").strip()
    value = value.casefold()
    return "" if value in _UNKNOWN else value


def name_links(raw, groups):
    """Every same-name cross-source pair in the eligible cohort is a risk link."""
    if groups is None or not raw.index.is_unique or not groups.index.is_unique or groups.isna().any():
        raise ValueError("Complete unique spatial groups required")
    if not groups.index.isin(raw.index).all():
        raise ValueError("Group rows do not belong to the raw source")
    frame = raw.loc[groups.index, ["source_dataset", "Sample", "source_sample"]]
    buckets = {}
    for i, row in frame.iterrows():
        source = row.source_dataset
        if pd.isna(source) or source not in ("GEOROC", "Mamani09 bootstrap"):
            continue
        geo = source == "GEOROC"
        label = _name(row.source_sample if geo else row.Sample, georoc=geo)
        if label:
            buckets.setdefault(label, [[], []])[int(geo)].append(i)
    return [(label, left, right) for label, (mamani, georoc) in sorted(buckets.items())
            for left in sorted(mamani) for right in sorted(georoc)]


def merge_constraints(groups, links):
    """Merge whole spatial groups transitively; deterministic representative."""
    if groups is None or not groups.index.is_unique or groups.isna().any():
        raise ValueError("Complete unique spatial groups required")
    parent = {value: value for value in groups.unique()}

    def root(value):
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    for left, right in links:
        if left not in groups.index or right not in groups.index:
            raise ValueError("Constraint references an ineligible row")
        a, b = sorted((root(groups.at[left]), root(groups.at[right])))
        parent[b] = a
    return groups.map(root).astype(groups.dtype).rename(groups.name)


def group_reported_names(raw, spatial_groups):
    pairs = name_links(raw, spatial_groups)
    return merge_constraints(spatial_groups, [(left, right) for _, left, right in pairs])


def publication_sensitivity(raw, groups):
    """GEOROC citation-code constraints as a separate stress scenario, not identity."""
    pubs = {}
    frame = raw.loc[groups.index, ["source_dataset", "source_publication"]]
    for i, row in frame.iterrows():
        if pd.notna(row.source_dataset) and row.source_dataset == "GEOROC":
            for code in set(re.findall(r"\[(\d+)\]", str(row.source_publication))):
                pubs.setdefault(code, []).append(i)
    links = []
    rows = []
    for code, members in sorted(pubs.items()):
        members = sorted(members)
        links.extend((members[0], i) for i in members[1:])
        rows.append({"citation_id": code, "rows": len(members),
                     "groups": int(groups.loc[members].nunique())})
    return merge_constraints(groups, links), rows
