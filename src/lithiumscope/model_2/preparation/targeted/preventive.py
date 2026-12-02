"""Persist actual fit-only treatment alternatives, with parent and transform evidence."""
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_table,write_json
from .treatment_paths import treatment_path
from .population_arms import ARMS,materialize
from .feature_arms import FEATURE_ARMS,transform_data


def prepare_alternatives(directory,frame,plans,cfg):
    policy=cfg["training"]["targeted_preparation"]
    seed=int(cfg["model"]["random_seed"])
    summary=[]
    for (fold,inner),plan in plans.groupby(["outer_fold","inner_fold"],sort=True):
        folder=Path(directory)/"train_treatments"/f"outer_{fold}_inner_{inner}"
        folder.mkdir(parents=True,exist_ok=True)
        positions=plan.position.to_numpy(int)
        y=plan.original_label.to_numpy(int)
        x=frame.iloc[positions,2:]
        if set(y)!={0,1}:
            raise ValueError(f"Prepared TRAIN lacks both classes: {fold}/{inner}")
        # Fit alternatives separately, not their Cartesian product. No classifier fit.
        for kind,arms in (("population",ARMS),("features",FEATURE_ARMS)):
            for arm in arms:
                row={"outer_fold":int(fold),"inner_fold":int(inner),"kind":kind,"arm":arm,
                    "input_rows":len(plan),"state":"blocked"}
                try:
                    if kind=="population":
                        data=materialize(frame,plan,arm,policy,seed+int(fold)*100+int(inner))
                        if not set(data["parent_a"])<=set(positions) or not set(data["parent_b"])<=set(positions):
                            raise ValueError("Treatment parents outside eligible TRAIN")
                        labels=data["y"]
                        weights=data["weights"]
                        row.update(generated=int(data["generated"].sum()),
                            output_rows=len(labels),positive_rows=int(labels.sum()),negative_rows=int((labels==0).sum()),
                            positive_weight=float(weights[labels==1].sum()),negative_weight=float(weights[labels==0].sum()),
                            output_features=data["x"].shape[1],
                            effective_group_share=float(pd.Series(weights).groupby(data["groups"]).sum().max()/weights.sum()))
                    else:
                        data=transform_data(x,y,arm,seed+int(fold)*100+int(inner))
                        data.update(original_positions=positions,y=y)
                        row.update(generated=0,output_rows=len(y),positive_rows=int(y.sum()),negative_rows=int((y==0).sum()),
                            output_features=data["x"].shape[1])
                    path=folder/kind/f"{arm}.npz"
                    path.parent.mkdir(parents=True,exist_ok=True)
                    np.savez_compressed(path,**data)
                    row.update(state="complete",path=path.relative_to(directory).as_posix(),sha256=file_sha256(path))
                except ValueError as exc:
                    row["reason"]=str(exc)
                if row["state"]!="complete" and (kind,arm) in (("population","reference"),("features","v4")):
                    raise ValueError(f"Required control failed: {fold}/{inner} {kind}/{arm}: {row.get('reason')}")
                summary.append(row)
    table=pd.DataFrame(summary)
    write_table(directory/"preventive_treatments.csv",table)
    result={"partitions":int(plans[["outer_fold","inner_fold"]].drop_duplicates().shape[0]),
        "complete":int(table.state.eq("complete").sum()),"blocked":int(table.state.eq("blocked").sum()),
        "population_arms":list(ARMS),"feature_arms":list(FEATURE_ARMS),
        "synthetic_rows_are_descriptor_only":True,"model_fits":0,"validation_rows_resampled":0,
        "selection":"compare_during_training_not_selected_by_preparation"}
    write_json(directory/"preventive_treatments.json",result)
    return result


def load_alternative(directory,fold,inner,kind,arm,expected_positions):
    """Training consumes the materialized alternative only for its exact fitting partition."""
    table=pd.read_csv(Path(directory)/"preventive_treatments.csv")
    match=table.loc[table.outer_fold.eq(fold)&table.inner_fold.eq(inner)&table.kind.eq(kind)&table.arm.eq(arm)]
    if len(match)!=1 or match.iloc[0].state!="complete":
        raise ValueError("Requested treatment unavailable")
    row=match.iloc[0]
    path=treatment_path(directory,row.path)
    if not path.resolve().is_relative_to(Path(directory).resolve()) or file_sha256(path)!=row.sha256:
        raise ValueError("Prepared treatment integrity mismatch")
    with np.load(path,allow_pickle=False) as archive:
        data={k:archive[k] for k in archive.files}
    expected=np.asarray(expected_positions,int)
    if not np.array_equal(data["original_positions"],expected):
        raise ValueError("Prepared treatment partition differs")
    if kind=="population" and (not np.isin(data["parent_a"],expected).all()
            or not np.isin(data["parent_b"],expected).all()):
        raise ValueError("Prepared treatment parent escapes TRAIN")
    if not np.isfinite(data["x"]).all() or set(data["y"])!={0,1} or len(data["x"])!=len(data["y"]):
        raise ValueError("Invalid prepared training alternative")
    return data
