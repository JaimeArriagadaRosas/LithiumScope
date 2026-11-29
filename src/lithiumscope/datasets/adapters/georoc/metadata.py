"""Conservative GEOROC rock labels; raw provenance is always retained."""
import re

import pandas as pd

# A single reported label followed by its citation, not a composite description.
_SINGLE_ROCK = re.compile(r"^\s*/?\s*([^/\[\]]+?)\s*\[\d+\]\s*$")


def reported_rock_label(raw):
    if pd.isna(raw):
        return pd.NA
    match = _SINGLE_ROCK.fullmatch(str(raw))
    if not match:
        return pd.NA
    label = match[1].strip()
    return label if label and label.casefold() not in {"unknown", "not reported", "not given", "n/a", "na", "none", "nan"} else pd.NA


def add_reported_rock(frame):
    """Fill only a missing Rock_type; never infer age or Mamani domain."""
    if "source_rock_class" not in frame:
        return frame
    result = frame.copy()
    if "Rock_type" not in result:
        result["Rock_type"] = pd.Series(pd.NA, index=result.index, dtype="string")
    blank = result["Rock_type"].isna() | result["Rock_type"].astype("string").str.strip().eq("").fillna(False)
    result.loc[blank, "Rock_type"] = result.loc[blank, "source_rock_class"].map(reported_rock_label)
    return result
