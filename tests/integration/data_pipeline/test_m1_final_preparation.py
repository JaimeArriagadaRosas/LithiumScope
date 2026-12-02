from pathlib import Path

from lithiumscope.experiments.data_lab.preparation import dispositions


def test_source_decisions_fail_closed_and_do_not_re_retire_reopened(monkeypatch, tmp_path):
    key = "chen_global_arcs_2020"
    history = tmp_path / "history" / key
    history.mkdir(parents=True)
    (history / "reopen.json").write_text("{}")
    monkeypatch.setattr(dispositions.source_catalog, "retirement", lambda *a, **kw: None)
    def forbidden(*args, **kwargs):
        raise AssertionError("No retirement without verified complete evidence")
    monkeypatch.setattr(dispositions.source_catalog, "retire", forbidden)
    profiles = {key: {"path": Path("profile"), "record": {"manifest_sha256": "hash"},
                      "manifest": {"source_sha256": {"file": "sha"}, "summary": {}}, "history": []}}
    rows = dispositions.apply_decisions(profiles, {}, tmp_path)
    assert next(r for r in rows if r["source"] == key)["state"] == "reopened_requires_review"
    assert all(r["state"] == "blocked" for r in rows if r["source"] != key)
    assert all(r["approved_rows"] == 0 for r in rows)


def test_recovery_identity_does_not_read_lithium_and_blocks_ambiguity():
    import pandas as pd
    from lithiumscope.experiments.data_lab.preparation.recovery import independent_links
    row = {"source_sample":"A", "Latitude":-20., "Longitude":-70.,
           "SiO2":50., "TiO2":1., "Al2O3":15., "MnO":.1, "MgO":5.}
    base = pd.DataFrame([{**row,"Li_icpms":10.}])
    new = pd.DataFrame([{**row,"Li_icpms":999.}])
    found = independent_links(base,new)
    assert len(found)==1 and found.unique_link.all() and not found.target_used.any()
    ambiguous = independent_links(base,pd.concat([new,new],ignore_index=True))
    assert len(ambiguous)==2 and not ambiguous.unique_link.any()


def test_ilr_is_orthonormal_scale_invariant_and_train_only():
    import numpy as np
    import pandas as pd
    from lithiumscope.experiments.data_lab.preparation.variants import fit_variant, transform, helmert
    from lithiumscope.model_1.training.preprocessing.tabular import OXIDES
    train=pd.DataFrame([np.arange(1,11),np.arange(2,12)],columns=OXIDES,dtype=float)
    reserved=train.iloc[:1].copy()*10
    state=fit_variant(train,OXIDES,[],"ilr_oxides")
    assert np.allclose(helmert(10).T@helmert(10),np.eye(9))
    assert np.allclose(transform(train.iloc[:1],state),transform(reserved,state))
    reserved.iloc[0,0]=0
    reserved.iloc[0,1]=np.nan
    assert np.isfinite(transform(reserved,state).to_numpy()).all()
    assert state["zero_fill"][OXIDES[0]]==.5
    assert state["missing_fill"][OXIDES[1]]==2.5


def test_missing_indicators_use_only_train_and_categories_are_ablated():
    import pandas as pd
    from lithiumscope.experiments.data_lab.preparation.variants import fit_variant,transform
    train=pd.DataFrame({"SiO2":[1.,2.],"MgO":[None,1.],"Rock_type":["a","b"]})
    held=pd.DataFrame({"SiO2":[None],"MgO":[None],"Rock_type":["c"]})
    state=fit_variant(train,["SiO2","MgO"],["Rock_type"],"chemistry_missing_indicators")
    assert state["indicator_columns"]==["MgO"]
    assert transform(held,state).missing_MgO.tolist()==[1.]
    assert "missing_SiO2" not in transform(held,state)
    ablation=fit_variant(train,["SiO2","MgO"],["Rock_type"],"without_categories")
    assert list(transform(held,ablation))==["SiO2","MgO"]


def test_m1_preparation_dispatch_does_not_run_old_generic_campaign(monkeypatch):
    from lithiumscope.experiments.data_lab import workflow
    from lithiumscope.experiments.data_lab.preparation import runner
    calls=[]
    monkeypatch.setattr(runner,"run",lambda source: calls.append(source) or ("complete",{"model_fits":0}))
    assert workflow.prepare("model_1",Path("combined.csv"))==("complete",{"model_fits":0})
    assert calls==[Path("combined.csv")]


def test_fold_contract_preserves_outer_and_inner_membership():
    import numpy as np
    import pandas as pd
    from lithiumscope.experiments.data_lab.preparation.fold_preparation import prepare_folds
    from lithiumscope.experiments.generalization.partitions import partitions
    from lithiumscope.core.scientific.evaluation.fold_profiles import fold_protocol
    from lithiumscope.model_1.training.preprocessing.tabular import OXIDES
    n=12
    x=pd.DataFrame({c:np.arange(1,n+1,dtype=float) for c in OXIDES})
    x.loc[::2,"P2O5"]=np.nan
    y=pd.Series(np.arange(n,dtype=float))
    groups=pd.Series(["g"+str(i//2) for i in range(n)])
    data=(x,y,groups,pd.Series(["A"]*n),np.ones(n,dtype=bool),OXIDES,[])
    cfg={"validation":{"outer_folds":3,"inner_folds":2}}
    plan=partitions("model_1",data,cfg)
    protocol=fold_protocol(x,y,groups,[(a,b) for a,b,_ in plan],strategy="group_kfold_spatial")
    _,_,table,states,splits,coverage=prepare_folds(data,cfg,protocol)
    assert len(table)==36 and len(states)==36
    assert table.state.eq("ready").all()
    assert table.generated_rows.eq(0).all() and table.model_fits.eq(0).all()
    for fold in splits:
        assert not set(fold["train"]) & set(fold["test"])
        for inner in fold["inner"]:
            assert not set(inner["train"]) & set(fold["test"])


def test_cold_m1_snapshot_calls_canonical_preparation_and_reuses_snapshot(tmp_path, monkeypatch):
    import pandas as pd
    from lithiumscope.experiments.generalization import prepared
    from lithiumscope.model_1.preparation.training_data import prepare_training_data
    from lithiumscope.core.scientific.evaluation.fold_profiles import fold_protocol
    from lithiumscope.model_1.validation.spatial import materialize_regression_splits
    from lithiumscope.experiments.generalization.partitions import partitions
    source = tmp_path / "combined.csv"
    pd.DataFrame({"Li_icpms":[10.,20.,30.,40.,50.,60.,70.,80.,90.,100.],
        "SUM (no water)":[98.]*10,"SiO2":[50.+i for i in range(10)],
        "Longitude":[-70.-i for i in range(10)],"Latitude":[-20.]*10,
        "source_dataset":["GEOROC"]*10}).to_csv(source,index=False)
    before=source.read_bytes()
    # Isolate only the cache identity; execute actual production preparation,
    # persistence, reloading and partition checks, not a mocked import.
    monkeypatch.setattr(prepared,"identity",lambda *args:"cold_m1")
    original=prepare_training_data(source)
    snapshot,eda=prepared.prepare_version("model_1",source,run_eda=False,root=tmp_path/"snapshots")
    data=prepared.load_snapshot(snapshot,snapshot.name)
    x,y,groups,_,eligible,numeric,categorical=data
    assert eda is None and len(x)==10
    assert x.index.tolist()==original.x.index.astype(str).tolist()
    assert list(x.columns)==list(original.x.columns)==numeric+categorical
    pd.testing.assert_frame_equal(x,original.x.set_axis(x.index),check_dtype=False)
    assert y.tolist()==original.y.tolist() and groups.tolist()==original.groups.tolist()
    cfg={"validation":{"outer_folds":5,"inner_folds":2}}
    splits,strategy=materialize_regression_splits(original.x,original.y,original.groups,5,42,require_groups=True)
    expected=fold_protocol(original.x,original.y,original.groups,splits,strategy=strategy)
    plan=partitions("model_1",data,cfg)
    assert fold_protocol(x,y,groups,[(a,b) for a,b,_ in plan],
                         eligible=eligible,strategy=strategy)==expected
    assert prepared.prepare_version("model_1",source,run_eda=False,root=tmp_path/"snapshots")==(snapshot,None)
    assert source.read_bytes()==before


def test_legacy_merge_uses_archived_observed_digest_without_certifying_lineage(tmp_path,monkeypatch):
    import json
    from lithiumscope.core.reproducibility.hashing import file_sha256
    from lithiumscope.experiments.data_lab.preparation import historical_lineage as module
    root=tmp_path/"project"
    root.mkdir()
    merge=root/"merge.json"
    merge.write_text(json.dumps({"georoc_files":[r"D:\\old\\raw.csv"]}))
    monkeypatch.setattr(module,"LEGACY_MERGE_SHA",file_sha256(merge))
    archive=tmp_path/"results"/module.RAW_REVIEW
    archive.mkdir(parents=True)
    inventory=archive/"raw_inventory.json"
    inventory.write_text(json.dumps([{"file":"raw.csv","state":"raw_hash_unverified","sha256":"a"*64}]))
    manifest=archive/"manifest.json"
    manifest.write_text(json.dumps({"source_sha256":module.BASE_SHA,
        "scope":"m1_raw_measurements_recovery","outputs":{"raw_inventory.json":file_sha256(inventory)}}))
    monkeypatch.setattr(module,"RAW_REVIEW_SHA",file_sha256(manifest))
    settings={"audit_path":"merge.json"}
    hashes,kind=module.lineage(root,settings,tmp_path/"results")
    assert hashes=={"raw.csv":{"a"*64}}
    assert kind=="archived_observed_bytes_unverified_merge"
    import pytest
    inventory.write_text("[]")
    with pytest.raises(ValueError,match="Historical output differs"):
        module.lineage(root,settings,tmp_path/"results")
    merge.write_text(json.dumps({"georoc_files":["raw.csv"],"combined_sha256":"b"*64}))
    with pytest.raises(ValueError,match="another source"):
        module.lineage(root,settings,tmp_path/"results")


def test_independent_recovery_reuses_normalized_sample_names_without_lithium():
    import pandas as pd
    from lithiumscope.experiments.data_lab.preparation.recovery import independent_links
    a={"source_sample":"AB-12 [123]","Latitude":-20.,"Longitude":-70.,
       "SiO2":50.,"TiO2":1.,"Al2O3":15.,"MnO":.1,"MgO":5.}
    b={**a,"source_sample":"ab12","Li_icpms":999.}
    links=independent_links(pd.DataFrame([{**a,"Li_icpms":10.}]),pd.DataFrame([b]))
    assert len(links)==1 and links.unique_link.all() and not links.target_used.any()


def test_evaluation_checks_every_matrix_before_fitting():
    import numpy as np
    import pandas as pd
    import pytest
    from lithiumscope.experiments.data_lab.evaluation.checkpoint import verified_matrices
    from lithiumscope.experiments.data_lab.preparation.fold_preparation import prepare_folds
    from lithiumscope.experiments.generalization.partitions import partitions
    from lithiumscope.core.scientific.evaluation.fold_profiles import fold_protocol
    from lithiumscope.model_1.training.preprocessing.tabular import OXIDES
    n=18
    x=pd.DataFrame({c:np.arange(1,n+1,dtype=float) for c in OXIDES})
    x.loc[::2,"P2O5"]=np.nan
    y=pd.Series(np.arange(n,dtype=float))
    groups=pd.Series(["g"+str(i//2) for i in range(n)])
    data=(x,y,groups,pd.Series(["A"]*n),np.ones(n,dtype=bool),OXIDES,[])
    cfg={"validation":{"outer_folds":3,"inner_folds":2}}
    plan=partitions("model_1",data,cfg)
    protocol=fold_protocol(x,y,groups,[(a,b) for a,b,_ in plan],strategy="group_kfold_spatial")
    _,_,table,states,_,_=prepare_folds(data,cfg,protocol)
    matrices=verified_matrices(data,plan,table,states)
    assert len(matrices)==36
    table.loc[0,"reserved_sha256"]="bad"
    with pytest.raises(ValueError,match="Prepared matrix differs"):
        verified_matrices(data,plan,table,states)


def test_inner_selection_rejects_outer_predictions_and_tail_regression():
    import pandas as pd
    import pytest
    from lithiumscope.experiments.data_lab.evaluation.metrics import choose_inner
    truth=[10.,60.,20.,70.]
    rows=[]
    for arm,pred in (("reference",[15.,50.,25.,60.]),
                     ("without_categories",[10.,49.,20.,59.]),
                     ("ilr_oxides",[11.,55.,21.,65.])):
        rows.extend({"arm":arm,"row_id":str(j),"inner_fold":j//2+1,"actual":y,
                     "prediction":p} for j,(y,p) in enumerate(zip(truth,pred)))
    table=pd.DataFrame(rows)
    chosen,records=choose_inner(table,2)
    assert chosen=="ilr_oxides"
    assert not next(r for r in records if r["arm"]=="without_categories")["eligible"]
    with pytest.raises(ValueError,match="only inner"):
        choose_inner(table.assign(inner_fold=0),2)


def test_evaluation_reuses_only_complete_matching_verified_outputs(tmp_path):
    from lithiumscope.experiments.data_lab.evaluation import reuse
    from lithiumscope.results.atomic_exports import write_json
    from lithiumscope.core.reproducibility.hashing import file_sha256
    path=tmp_path/"evaluation_1"
    path.mkdir()
    for name in reuse.ARTIFACTS:
        (path/name).write_text("evidence")
    manifest={"signature":"same","state":"complete","preparation_manifest_sha256":reuse.MANIFEST_SHA,
        "expected_fits":240,"successful_fits":240,"promotion":False,
        "artifacts":{n:file_sha256(path/n) for n in reuse.ARTIFACTS}}
    write_json(path/"manifest.json",manifest)
    assert reuse.reusable(tmp_path,"same",240)==path
    assert reuse.reusable(tmp_path,"changed",240) is None
    (path/"fits.csv").write_text("changed")
    assert reuse.reusable(tmp_path,"same",240) is None
