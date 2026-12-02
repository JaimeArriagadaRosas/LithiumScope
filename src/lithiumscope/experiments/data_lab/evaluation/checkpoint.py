"""Read the reviewed preparation, including its explicitly bounded lineage caveat."""
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.results.organization.run_paths import eda_run
from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import DATA_DIR, RESULTS_DIR
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.experiments.generalization.partitions import partitions
from lithiumscope.experiments.generalization.prepared import load_snapshot
from lithiumscope.core.scientific.evaluation.fold_profiles import fold_protocol
from ..preparation.evidence import BASE_SHA, checked_file, read
from ..preparation.fold_preparation import matrix_digest
from ..preparation.variants import VARIANTS, fit_variant, transform

RUN = "preparation_20261128T124459_687884Z_45f50894"
MANIFEST_SHA = "b0c0492c6fc75274e7f2a0faa7de5364a9defc2bf3db46859cb8d6f43957040d"
KNOWN_LIMITATION = {"historical_originals":"Original bytes reviewed; legacy merge provenance remains uncertified"}


def validate_manifest(manifest):
    summary=manifest["summary"]
    if (manifest["state"]!="partial" or manifest["failures"]!=KNOWN_LIMITATION
            or manifest["scope"]!="M1_final_train_only_preparation_not_predictive_evaluation"
            or manifest["source_sha256"]!=BASE_SHA
            or manifest["source_unchanged"] is not True or manifest["production_changed"] is not False
            or any(summary[k]!=v for k,v in {"rows":3420,"features":33,"groups":244,
                "fold_partitions":30,"variant_checks":120,"ready":120,"blocked":0,
                "new_rows_approved":0,"model_fits":0,"measurement_proposals":0}.items())):
        raise ValueError("Preparation differs from reviewed scientific checkpoint")


def verified_matrices(data, plan, readiness, contracts):
    x,y,groups,_,eligible,numeric,categorical=data
    expected={(fold,i,arm) for fold,(_,_,inner) in enumerate(plan,1)
              for i in range(len(inner)+1) for arm in VARIANTS}
    keys=["outer_fold","inner_fold","arm"]
    indexed=readiness.set_index(keys,verify_integrity=True)
    states={(r["outer_fold"],r["inner_fold"],r["arm"]):r["contract"] for r in contracts}
    if set(indexed.index)!=expected or set(states)!=expected or len(contracts)!=len(expected):
        raise ValueError("Incomplete or duplicate preparation contracts")
    matrices={}
    for fold,(train,test,inner) in enumerate(plan,1):
        for i,(fit,held) in enumerate([(train,test),*inner]):
            fit=fit[eligible[fit]]
            if (np.intersect1d(fit,held).size or set(groups.iloc[fit]) & set(groups.iloc[held])
                    or (i and np.intersect1d(np.r_[fit,held],test).size)):
                raise ValueError("Spatial or nested partition overlap")
            for arm in VARIANTS:
                key=(fold,i,arm)
                row,state=indexed.loc[key],states[key]
                xx,hh=x.iloc[fit],x.iloc[held]
                expected_state=fit_variant(xx,numeric,categorical,arm)
                if (row["state"]!="ready" or state!=expected_state
                        or canonical_json_hash(state)!=row["transform_sha256"]
                        or row["generated_rows"]!=0 or row["removed_rows"]!=0 or row["model_fits"]!=0):
                    raise ValueError(f"Invalid TRAIN contract: {key}")
                a,b=transform(xx,state),transform(hh,state)
                if (matrix_digest(a)!=row["fit_sha256"] or matrix_digest(b)!=row["reserved_sha256"]
                        or not a.index.equals(xx.index) or not b.index.equals(hh.index)):
                    raise ValueError(f"Prepared matrix differs: {key}")
                matrices[key]=(fit,held,a,b,state)
    return matrices


def load_checkpoint(source, *, root=RESULTS_DIR, data_root=DATA_DIR):
    root,data_root=Path(root),Path(data_root)
    checked_file(source,BASE_SHA)
    directory=root/"model_1/data_preparation/preparation"/RUN
    manifest=read(checked_file(directory/"manifest.json",MANIFEST_SHA))
    validate_manifest(manifest)
    for name,digest in manifest["artifacts"].items():
        if Path(name).name!=name or "/" in name or chr(92) in name:
            raise ValueError("Invalid evidence path")
        checked_file(directory/name,digest)
    if manifest["versions"]!={k:version(k) for k in manifest["versions"]}:
        raise ValueError("Preparation package versions changed; review compatibility")
    preparation_code=Path(__file__).resolve().parent.parent/"preparation"
    for name,digest in manifest["implementation_sha256"].items():
        # Accept only the sealed original or the exact reviewed path-only revision.
        allowed = {'evidence.py': ('9730cef24f574ae066aed54bbfd3640aa7127906e1f67739f793df7f3bb7e057', '906f373a51fa62f3ebc35050e912fd40f9524e11b072c68f8063290909330293'), 'runner.py': ('7c0b68406b9568f5f17cad03fb52f321573ec2643a7dfeceb6436ff66e5999f9', '82e6132e02e95a75f8c8d99a154137c179605534132ba93d4723c6abb0502c6c'), 'historical_lineage.py': ('b500bd2f8aacd26a5de52e324b42d7993c19d922f283cee3ee0fb1d9ed105875', '7c4eec3f24395d1e913359b936698f9f57f1a5b9319df2976def4b84ea37a28a')}
        actual = file_sha256(preparation_code/name)
        if actual != digest and allowed.get(name) == (digest, actual):
            checked_file(preparation_code/name,actual)
        else:
            checked_file(preparation_code/name,digest)
    snapshot=data_root/"processed/model_1/prepared_versions"/manifest["prepared_identity"]
    checked_file(snapshot/"manifest.json",manifest["prepared_manifest_sha256"])
    data=load_snapshot(snapshot,snapshot.name)
    x,y,groups,_,eligible,_,_=data
    if not eligible.all() or (len(x),len(x.columns),groups.nunique())!=(3420,33,244):
        raise ValueError("Frozen snapshot membership differs")
    cfg=load_config("model_1")
    eda=eda_run(root, "model_1", manifest["eda_run_id"])
    e=read(checked_file(eda/"manifest.json",manifest["eda_manifest_sha256"]))
    if e["effective_config"]!=cfg:
        raise ValueError("M1 configuration changed since preparation")
    plan=partitions("model_1",data,cfg)
    split=[{"fold":fold,"train":a.tolist(),"test":b.tolist(),
            "inner":[{"train":i.tolist(),"validation":j.tolist()} for i,j in inner]}
           for fold,(a,b,inner) in enumerate(plan,1)]
    if (split!=read(directory/"partitions.json") or fold_protocol(x,y,groups,
            [(a,b) for a,b,_ in plan],eligible=eligible,strategy="group_kfold_spatial")!=manifest["development_protocol"]):
        raise ValueError("Frozen partition contract differs")
    matrices=verified_matrices(data,plan,pd.read_csv(directory/"treatments.csv"),
                               read(directory/"transform_contracts.json"))
    return directory,manifest,data,plan,matrices
