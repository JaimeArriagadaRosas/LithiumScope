"""Cache the exact descriptive EDA inputs without rerunning preparation on a hit."""
from __future__ import annotations

import json
import re
from pathlib import Path

from lithiumscope.results.organization.run_paths import eda_run
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.core.logging.session import get_logger
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.eda_artifacts import verify_eda


def index_path(group, key):
    if group not in {"model_1", "model_2"}:
        raise ValueError("Unknown model group")
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", key):
        raise ValueError("Invalid EDA cache identity")
    directory = RESULTS_DIR / group / "eda" / "index"
    return directory / (key + ".json")


def lookup(group, source, key):
    path=index_path(group,key)
    if not path.is_file():
        return None
    try:
        record=json.loads(path.read_text(encoding="utf-8"))
        name=record["eda_run_id"]
        if not isinstance(name,str) or not name.startswith("eda_") or Path(name).name!=name or "/" in name or chr(92) in name:
            raise ValueError("Invalid EDA run identity")
        evidence=eda_run(RESULTS_DIR, group, name)
        manifest=json.loads((evidence/"manifest.json").read_text(encoding="utf-8"))
        if (record["key"]==key and manifest.get("model_group")==group
                and manifest.get("source_sha256")==file_sha256(source)
                and (group != "model_1" or (manifest.get("preparation_policy") is None
                     and manifest.get("training_admission_authorized") is not False))
                and manifest.get("training_reusable") is False
                and file_sha256(evidence/"manifest.json")==record["manifest_sha256"]
                and verify_eda(evidence,record["signature"])):
            return evidence
    except (OSError,ValueError,TypeError,KeyError):
        get_logger("results.eda_cache").warning("Invalid EDA index model=%s key=%s",group,key)
    return None


def record(group, source, evidence, key, current_key):
    evidence=Path(evidence)
    if current_key != key:
        raise ValueError("EDA inputs changed during analysis")
    manifest=json.loads((evidence/"manifest.json").read_text(encoding="utf-8"))
    if evidence.resolve()!=eda_run(RESULTS_DIR, group, evidence.name).resolve() or manifest.get("model_group")!=group or manifest.get("source_sha256")!=file_sha256(source):
        raise ValueError("EDA source or owner mismatch")
    if group == "model_1" and (manifest.get("preparation_policy") is not None
                               or manifest.get("training_admission_authorized") is False):
        raise ValueError("Research-only EDA cannot enter ordinary cache")
    if manifest.get("training_reusable") is not False or not verify_eda(evidence,manifest["signature"]):
        raise ValueError("EDA integrity failure")
    write_json(index_path(group,key),{"key":key,"eda_run_id":evidence.name,
        "signature":manifest["signature"],"manifest_sha256":file_sha256(evidence/"manifest.json")})
    get_logger("results.eda_cache").info("Indexed EDA model=%s run=%s",group,evidence.name)
