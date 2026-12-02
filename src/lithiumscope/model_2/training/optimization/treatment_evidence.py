"""Export bounded search evidence without replaying any estimator."""
import json
import pandas as pd
from lithiumscope.results.atomic_exports import write_table


def export_trials(study,storage_path,expected_folds):
    from lithiumscope.model_2.representation_names import spectral_name
    rows=[]
    for trial in study.get_trials(deepcopy=False):
        refinement=[trial.user_attrs.get(f"refinement_fold_{i}") for i in range(1,expected_folds+1)]
        refined=all(r is not None for r in refinement)
        extra={}
        if refined:
            for key in ("auc","ap","gap","train_auc","prevalence"):
                extra[f"refinement_{key}_mean"]=sum(r[key] for r in refinement)/expected_folds
                extra.update({f"inner_{i}_{key}":r[key] for i,r in enumerate(refinement,1)})
            extra["refinement_auc_std"]=trial.user_attrs["refinement_auc_std"]
            extra.update({f"inner_{i}_objective":trial.user_attrs.get(f"fold_{i}_metric") for i in range(1,expected_folds+1)})
        rows.append({"trial":trial.number,"state":trial.state.name,"matched_startup":trial.number<4,
            "population_treatment":trial.params.get("population_treatment"),
            "spectral_treatment":trial.params.get("spectral_treatment"),
            "spectral_treatment_name":spectral_name(trial.params.get("spectral_treatment")),
            "roc_auc_mean":(extra["refinement_auc_mean"] if refined else trial.value) if trial.state.name=="COMPLETE" else None,
            "objective_mean":trial.value if trial.state.name=="COMPLETE" else None,
            "evaluated_folds":trial.user_attrs.get("evaluated_inner_folds",0),
            **{f"inner_{i}_auc":trial.user_attrs.get(f"fold_{i}_metric") for i in range(1,expected_folds+1)},
            "params_json":json.dumps(trial.params,sort_keys=True),**extra})
    return write_table(storage_path.with_name(storage_path.stem+"_treatment_trials.csv"),pd.DataFrame(rows))


def collect_trials(context):
    tables=[]
    seen = set()
    for path in sorted(context.checkpoints.rglob("*_treatment_trials.csv")):
        relative = path.relative_to(context.checkpoints)
        if len(relative.parts) not in {2, 3}:
            continue
        algorithm = relative.parts[0]
        key = (algorithm, path.name)
        if key in seen:
            raise ValueError("Duplicate trial evidence for candidate/study")
        seen.add(key)
        table=pd.read_csv(path)
        table.insert(0,"algorithm",algorithm)
        table.insert(1,"study",path.stem.removesuffix("_treatment_trials"))
        tables.append(table)
    if not tables:
        return
    all_trials=pd.concat(tables,ignore_index=True)
    write_table(context.tables/"optuna_treatment_trials.csv",all_trials)
    startup=all_trials.loc[all_trials.matched_startup & all_trials.state.eq("COMPLETE")].copy()
    controls=startup.loc[startup.population_treatment.eq("reference")&startup.spectral_treatment.eq("v4"),
        ["algorithm","study","roc_auc_mean"]].rename(columns={"roc_auc_mean":"reference_auc"})
    paired=startup.merge(controls,on=["algorithm","study"],how="left",validate="many_to_one")
    paired["delta_auc_vs_matched_control"]=paired.roc_auc_mean-paired.reference_auc
    write_table(context.tables/"matched_treatment_comparison.csv",paired)
