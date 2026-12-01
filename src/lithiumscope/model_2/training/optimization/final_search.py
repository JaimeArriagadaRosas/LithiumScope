"""Only the winning family receives the final development search."""
import numpy as np
from sklearn.model_selection import GroupKFold

from lithiumscope.model_2.training.factory import create_model,get_algorithm
from lithiumscope.model_2.training.optimization.search_policy import parameter_space_for
from lithiumscope.model_2.training.optimization.optimizer import optimize_classifier_with_optuna
from lithiumscope.model_2.training.preprocessing.population_treatment import restrict_context


def optimize_winner(algorithm,device,seed,x,y,groups,lithium,context,optimization,inner_folds,q,fixed,root):
    context=restrict_context(context,x)
    trials=int(optimization.get("per_algorithm_trials",{}).get(algorithm,optimization["n_trials"]))
    splits=list(GroupKFold(n_splits=inner_folds).split(x,groups=groups))
    space=parameter_space_for(algorithm,get_algorithm(algorithm),optimization)
    pruning=optimization.get("pruning",{})
    def factory(params):
        return create_model(algorithm,device,seed,params,calibrated=False,row_context=context)
    from lithiumscope.runtime.console_status import Spinner
    spinner=Spinner(f"{algorithm} | optimización final").start()
    def progress(done,total):
        spinner.update(f"{algorithm} | optimización final {done}/{total} trials")
    from lithiumscope.resources.allocation.estimates import estimate_fit_demand
    from lithiumscope.resources.manager import fit_workload_scope
    demand=estimate_fit_demand(x,algorithm,folds=1,inner_folds=inner_folds,trials=trials,optimize=True)
    try:
        with fit_workload_scope(demand):
            params=optimize_classifier_with_optuna(factory,space,x,y,splits,n_trials=trials,device=device,
            groups=groups,random_seed=seed+5000,progress_callback=progress,
            storage_path=root/f"optuna_winner_{algorithm}.db",study_name=f"{algorithm}_winner_final_v2",
            pruning_enabled=bool(pruning.get("enabled",True)),startup_trials=int(pruning.get("startup_trials",3)),
            warmup_folds=int(pruning.get("warmup_folds",2)),lithium_values=np.asarray(lithium,float),
            label_quantile=q,fixed_threshold_ppm=fixed,targeted_startup=True,row_context=context,
            **({"refinement_policy":optimization["refinement_policy"]} if optimization.get("refinement_policy") is not None else {}))
        spinner.succeed(f"{algorithm} | optimización final completada")
    except BaseException:
        spinner.fail(f"{algorithm} | optimización final interrumpida")
        raise
    if not {"spectral_treatment","population_treatment"}<=set(params):
        raise ValueError("Missing selected final treatment")
    return params
