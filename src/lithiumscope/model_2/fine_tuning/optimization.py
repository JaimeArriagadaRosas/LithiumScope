"""Bounded, resumable optimization for the two shortlisted tree families."""
import numpy as np
from lithiumscope.core.scientific.optimization.optuna_contract import study_contract,run_bounded_study,record_fold,validate_splits
from lithiumscope.model_2.training.preprocessing.contracts import inner_fold_labels
from lithiumscope.model_2.training.optimization.treatment_sampler import make_sampler
from lithiumscope.model_2.training.optimization.optimizer import _sqlite_storage
from .objective import fold_metrics,fold_utilities


def optimize_refinement(factory,space,x,y,splits,*,n_trials,random_seed,progress_callback,
                        storage_path,study_name,lithium_values,label_quantile,fixed_threshold_ppm,
                        groups,row_context,policy):
    import optuna
    from lithiumscope.resources.manager import estimator_thread_scope
    from lithiumscope.model_2.training.optimization.treatment_evidence import export_trials
    if n_trials!=policy["trials"] or not 4<=n_trials<=12 or groups is None or row_context is None:
        raise ValueError("Invalid bounded M2 refinement search")
    splits=validate_splits(splits,x,y,groups)
    li=np.asarray(lithium_values,float)
    if li.shape!=(len(x),) or not np.isfinite(li).all() or (li<0).any():
        raise ValueError("Refinement requires aligned Li values")
    parts=[]
    for train,valid in splits:
        yt,yv,_=inner_fold_labels(li,train,valid,quantile=label_quantile,fixed_threshold=fixed_threshold_ppm)
        if set(yt)!={0,1} or set(yv)!={0,1}:
            raise ValueError("Single-class refinement inner fold")
        parts.append((train,valid,yt,yv))
    contract=study_contract(storage_path,x=x,y=y,groups=groups,splits=splits,seed=random_seed,
        budget=n_trials,pruning=[False,0,0],direction="maximize",parameter_space=space,
        estimator_factory=factory,model_group="model_2",
        extra={"refinement":policy,"lithium":li.tolist(),"label_quantile":label_quantile,
               "fixed_threshold_ppm":fixed_threshold_ppm,"row_context":row_context,
               "startup":"four_matched_deduplicated_first"})
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study=optuna.create_study(direction="maximize",storage=_sqlite_storage(storage_path),
        study_name=study_name,load_if_exists=bool(storage_path and study_name),
        sampler=make_sampler(random_seed,prefer_deduplicated=True),pruner=optuna.pruners.NopPruner())

    def objective(trial):
        params=space(trial)
        records=[]
        for train,valid,yt,yv in parts:
            model=factory(params)
            with estimator_thread_scope():
                model.fit(x.iloc[train],yt)
                records.append(fold_metrics(model,x.iloc[train],yt,x.iloc[valid],yv))
        scores=fold_utilities(records,policy)
        for step,(record,score) in enumerate(zip(records,scores,strict=True)):
            trial.set_user_attr(f"refinement_fold_{step+1}",record)
            record_fold(trial,score,step)
        trial.set_user_attr("refinement_auc_std",float(np.std([r["auc"] for r in records])))
        return float(np.mean(scores))
    report=run_bounded_study(study,objective,contract,storage_path=storage_path,
        progress_callback=progress_callback)
    if storage_path is not None:
        export_trials(study,storage_path,len(parts))
    return dict(report["best_params"])
