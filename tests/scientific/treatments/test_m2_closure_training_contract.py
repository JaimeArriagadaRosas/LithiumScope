from pathlib import Path
import pandas as pd
import pytest

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.model_2.training.preprocessing.closure_contract import verify_closure


@pytest.mark.parametrize("duplicate_arm", [False, True])
def test_training_closure_is_bound_to_current_preparation_and_artifacts(tmp_path, duplicate_arm):
    prepared=tmp_path/"preparation_test";prepared.mkdir()
    write_json(prepared/"manifest.json",{"rows":759})
    pd.DataFrame({"arm":["reference"]*408}).to_csv(prepared/"preventive_treatments.csv",index=False)
    folder=tmp_path/"model_2/data_preparation/closure/closure_test";folder.mkdir(parents=True)
    for name in ("treatment_statistics.csv","diagnostic_probes.csv"):
        (folder/name).write_text("state\nok\n")
    pd.DataFrame({"arm":["reference","site_group_weighted","v4","v4_deduplicated","group_capped","undersample"],
        "decision":["recommended"]*4+["discarded"]*2}).to_csv(folder/"treatment_decisions.csv",index=False)
    if duplicate_arm:
        path=folder/"treatment_decisions.csv"
        decisions=pd.read_csv(path)
        pd.concat([decisions,decisions.iloc[:1]],ignore_index=True).to_csv(path,index=False)
    manifest={"state":"complete","scope":"M2_data_closure_development_only",
        "prepared_identity":prepared.name,"prepared_manifest_sha256":file_sha256(prepared/"manifest.json"),
        "rows":759,"checks":408,"failed_checks":0,"model_fits":12,"diagnostic_fit_budget":12,
        "successful_diagnostic_fits":12,"archived_experiment_reused":False,"outer_test_used_for_selection":False,
        "artifacts":{p.name:file_sha256(p) for p in folder.glob("*.csv")}}
    write_json(folder/"manifest.json",manifest)
    pointer=tmp_path/"model_2/data_preparation/verification/treatments/closure/latest_complete.json"
    write_json(pointer,{"state":"complete","scope":manifest["scope"],"model_group":"model_2",
        "run":folder.relative_to(tmp_path).as_posix(),"files":{"manifest.json":file_sha256(folder/"manifest.json")}})
    if duplicate_arm:
        with pytest.raises(ValueError,match="Duplicate M2 closure treatment identities"):
            verify_closure(prepared,results=tmp_path)
        return
    assert verify_closure(prepared,results=tmp_path)["diagnostic_fits"]==12
    (folder/"diagnostic_probes.csv").write_text("tampered")
    with pytest.raises(ValueError,match="digest"):
        verify_closure(prepared,results=tmp_path)
