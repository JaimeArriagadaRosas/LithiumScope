"""Bind the approved training policy to the completed prepared-data closure."""
from pathlib import Path
import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.model_2.preparation.targeted.evidence import read_json

REQUIRED={"treatment_statistics.csv","diagnostic_probes.csv","treatment_decisions.csv"}


def verify_closure(prepared,*,results=RESULTS_DIR):
    results=Path(results).resolve()
    pointer=results/"model_2/data_preparation/verification/treatments/closure/latest_complete.json"
    record=read_json(pointer)
    root=(results/"model_2/data_preparation/closure").resolve()
    folder=(results/record["run"]).resolve()
    if (record.get("state")!="complete" or record.get("scope")!="M2_data_closure_development_only"
            or record.get("model_group")!="model_2" or folder.parent!=root or not folder.name.startswith("closure_")):
        raise ValueError("Missing approved M2 data closure; run 5 > 3 > 3 > 2")
    manifest=folder/"manifest.json"
    digest=file_sha256(manifest)
    if record["files"]["manifest.json"]!=digest:
        raise ValueError("M2 closure pointer digest differs")
    m=read_json(manifest)
    preparation=read_json(Path(prepared)/"manifest.json")
    if (m.get("state")!="complete" or m.get("scope")!="M2_data_closure_development_only"
            or m.get("prepared_identity")!=Path(prepared).name
            or m.get("prepared_manifest_sha256")!=file_sha256(Path(prepared)/"manifest.json")
            or m.get("rows")!=preparation["rows"] or m.get("checks")!=len(pd.read_csv(Path(prepared)/"preventive_treatments.csv"))
            or m.get("failed_checks")!=0 or m.get("model_fits")!=12
            or m.get("diagnostic_fit_budget")!=12 or m.get("successful_diagnostic_fits")!=12
            or m.get("archived_experiment_reused") is not False
            or m.get("outer_test_used_for_selection") is not False):
        raise ValueError("M2 closure is incomplete or belongs to different prepared data")
    if set(m["artifacts"])!=REQUIRED or any(file_sha256(folder/name)!=sha for name,sha in m["artifacts"].items()):
        raise ValueError("M2 closure evidence inventory or digest differs")
    decisions=pd.read_csv(folder/"treatment_decisions.csv").set_index("arm")
    if not decisions.index.is_unique:
        raise ValueError("Duplicate M2 closure treatment identities")
    if (not all(decisions.loc[a,"decision"]=="recommended" for a in ("reference","site_group_weighted","v4","v4_deduplicated"))
            or not all(decisions.loc[a,"decision"]=="discarded" for a in ("group_capped","undersample"))):
        raise ValueError("M2 closure decisions differ from approved treatment policy")
    return {"closure_id":folder.name,"closure_manifest_sha256":digest,
        "prepared_manifest_sha256":m["prepared_manifest_sha256"],"diagnostic_fits":12,
        "policy":"targeted_refinement_v2","approved_populations":["reference","site_group_weighted"],
        "approved_representations":["v4","v4_deduplicated"]}
