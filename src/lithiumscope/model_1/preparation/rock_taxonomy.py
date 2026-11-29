"""Candidate exact-label rock classification; no inference from chemistry or location."""
from __future__ import annotations

import re
import pandas as pd

ROCK_POLICY = "reported_lithology_v1"
UNKNOWN = {"", "unknown", "n/a", "na", "none", "nan", "not given", "not reported", "not specified", "null", "-"}
GROUPS = {
    "volcanic": (
        "andesite", "basalt", "dacite", "rhyolite", "lava", "basaltic andesite", "basalt andesite",
        "trachyandesite", "trachybasalt", "trachydacite", "trachyte", "rhyodacite", "shoshonite",
        "latite", "basaltic trachyandesite", "calc alkali basalt", "alkali basalt", "benmoreite", "obsidian",
        "rhyolite, cordierite", "rhyolite, andalusite", "basaltic andesite, olivine", "latite, quartz",
    ),
    "plutonic": (
        "granite", "granodiorite", "diorite", "gabbro", "monzonite", "monzodiorite", "monzogabbro",
        "monzogranite", "tonalite", "aplite", "diorite, quartz", "gabbro, hornblende",
        "diorite, quartz hornblende biotite", "diorite, amphibole", "diorite, hornblende", "gabbro, amphibole",
        "diorite, quartz hornblende", "granite, tourmaline", "granodiorite, biotite", "monzogranite, biotite",
        "monzonite, quartz", "monzonite, quartz hornblende", "tonalite, hornblende", "tonalite, hornblende biotite",
    ),
    "pyroclastic": ("tuff", "ignimbritic tuff", "lapilli tuff", "tuff breccia", "ash flow tuff", "ignimbrite", "pyroclastic sediment"),
    "volcaniclastic": ("volcanic breccia", "volcaniclastic breccia", "tuffaceous mudstone"),
    "volcanic_fragmental": ("pumice", "scoria"),
    "metamorphic": (
        "gneiss", "amphibolite", "granulite", "serpentinite", "eclogite", "blueschist", "slate", "phyllite",
        "metasedimentary rock", "meta arenite", "meta arkose", "metagreywacke", "metasandstone",
    ),
    "sedimentary": ("sandstone", "siltstone", "mudstone", "ooze, foraminiferal"),
    "ultramafic": ("peridotite", "wehrlite", "pyroxenite, olivine hornblende", "pyroxenite"),
    "igneous_other": ("dolerite", "lamprophyre"),
    "altered": ("greisen",),
}
REVIEW_LABELS = {"breccia", "vein", "quartzite", "hornblendite", "damtjernite", "porphyry"}
LABELS = {label: group for group, labels in GROUPS.items() for label in labels}
if len(LABELS) != sum(map(len, GROUPS.values())) or set(LABELS) & REVIEW_LABELS:
    raise ValueError("Conflicting rock taxonomy labels")


def classify_reported_rock(value):
    """Return (class, review state); never classify an unknown compound by substring."""
    if pd.isna(value):
        return "unknown", "missing_or_unreported"
    label = re.sub(r"\s+", " ", str(value).strip().casefold())
    if label in UNKNOWN:
        return "unknown", "missing_or_unreported"
    label = re.sub(r"[-_]", " ", label)
    label = re.sub(r"\s+", " ", label).strip()
    label = re.sub(r"\s*,\s*", ", ", label)
    if label in LABELS:
        return LABELS[label], "mapped_reported_label"
    return "other", "ambiguous_label" if label in REVIEW_LABELS else "unmapped_label"
