"""Real-row representative selection, only from the supplied TRAIN."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import numpy as np
import pandas as pd

BANDS = (5., 10., 20., 40., 60., 80., 100.)


def representative_positions(x, y, groups, sources, target, seed, *,
                             bands=BANDS, protect_above=None, adaptive=False):
    if not (x.index.is_unique and x.index.equals(y.index) and
            x.index.equals(groups.index) and x.index.equals(sources.index)):
        raise ValueError("Misaligned M1 TRAIN rows")
    if not 0 < target <= len(x):
        raise ValueError("Invalid retained size")
    if target == len(x):
        return np.arange(len(x))
    rng = np.random.default_rng(seed)
    rock = x.get("Rock_type", pd.Series("unknown", index=x.index)).fillna("unknown").astype(str)
    bins = np.searchsorted(bands, y.to_numpy(float), side="right")
    strata = list(zip(sources.astype(str), groups.astype(str), rock, bins, strict=True))
    protected = set() if protect_above is None else set(np.flatnonzero(y.to_numpy(float) >= protect_above))
    cells = {}
    for i, key in enumerate(strata):
        cells.setdefault(key, []).append(i)
    quality = x.notna().sum(axis=1).to_numpy()
    for cell in cells.values():
        if not protected.intersection(cell):
            best = np.asarray(cell)[quality[cell] == quality[cell].max()]
            protected.add(int(rng.choice(best)))
    if len(protected) > target:
        if not adaptive:
            raise ValueError(f"Cannot reduce to {target} without losing {len(protected)} strata")
        target = len(protected)
    remaining = np.asarray(sorted(set(range(len(x))) - protected), dtype=int)
    need = target - len(protected)
    if need:
        counts = Counter(strata[i] for i in remaining)
        weight = np.asarray([1 / np.sqrt(counts[strata[i]]) for i in remaining])
        if protect_above is None:
            weight *= (1 + quality[remaining]) / (1 + quality.max())
        protected.update(rng.choice(remaining, need, replace=False, p=weight / weight.sum()).tolist())
    keep = np.asarray(sorted(protected), dtype=int)
    if len(keep) != target or set(strata[i] for i in keep) != set(strata):
        raise ValueError("M1 selection lost strata")
    return keep


@dataclass(frozen=True)
class TrainingSelection:
    groups: pd.Series
    sources: pd.Series
    population_rows: int
    cohort_target: int | None
    seed: int

    def select(self, x, y):
        groups, sources = self.groups.loc[x.index], self.sources.loc[x.index]
        if not x.index.equals(y.index) or groups.isna().any():
            raise ValueError("Invalid selection input")
        if self.cohort_target is None:
            return x, y, groups
        target = min(len(x), int(np.ceil(len(x) * self.cohort_target / self.population_rows)))
        keep = representative_positions(x, y, groups, sources, target, self.seed, adaptive=True)
        return x.iloc[keep], y.iloc[keep], groups.iloc[keep]


def selection_for(prepared, config):
    settings = config.get("reduced_training", {})
    if not settings.get("active", False):
        return None
    if prepared.groups is None:
        raise ValueError("M1 selection requires spatial metadata")
    return TrainingSelection(prepared.groups, prepared.frame.get("source_dataset",
        pd.Series("unknown", index=prepared.x.index)), len(prepared.y),
        settings["selected_target"], int(config["validation"]["random_seed"]))
