"""Model-owned verification references, without duplicating scientific tables."""
from pathlib import Path

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.organization.layout import model_result_root

SCOPES = {"M2_data_closure_development_only": "closure",
          "development_only": "screening",
          "M1_final_data_closure_development_only": "closure",
          "M1_paired_development_only": "paired_evaluation"}


def write_treatment_reference(results, group, state, *, scope=None, run=None, reason=None, origin=None):
    results = Path(results).resolve()
    area = SCOPES.get(scope, "closure" if group == "model_1" else "screening")
    directory = model_result_root(results, group, "data_preparation") / "verification" / "treatments" / area
    record = {"state": state, "model_group": group, "scope": scope, "promotion": False}
    if run is not None:
        run = Path(run).resolve()
        relative = run.relative_to(results).as_posix()
        if not relative.startswith(group + "/"):
            raise ValueError("Treatment run must belong to its model")
        record["run"] = relative
        record["files"] = {name: file_sha256(run / name) for name in ("manifest.json", "summary.csv", "outer.csv")
                           if (run / name).is_file()}
        if "manifest.json" not in record["files"]:
            raise FileNotFoundError("Treatment manifest missing")
    if reason:
        record["reason"] = reason
    if origin:
        record["source_report"] = origin
    slot = "latest_complete.json" if state == "complete" else "latest_incomplete.json"
    result = write_json(directory / slot, record)
    if state == "complete":
        (directory / "latest_incomplete.json").unlink(missing_ok=True)
    return result
