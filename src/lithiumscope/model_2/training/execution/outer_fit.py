"""Fit and choose the operating policy without outer-test predictors or labels."""
from lithiumscope.model_2.training.calibration.operating import learn_operating_policy,fit_policy
from lithiumscope.model_2.training.execution.fold_utilities import _fit_estimator


def fit_outer(options,params,x_train,y_train,groups_train,train_idx,test_idx,scientific_fold,
              treatment_kwargs,spinner,fold,folds):
    algorithm,device,seed=options.algorithm,options.device,options.seed
    inner_folds,label=options.inner_folds,options.label
    operating_objective=options.operating_objective
    mode=options.calibration_mode
    frozen=inner_table=None
    evidence={}
    if operating_objective:
        spinner.update(f"{label} · fold {fold}/{folds} · umbral interno")
        if options.refinement_policy is not None:
            from lithiumscope.model_2.fine_tuning.calibration import choose_calibration
            mode,frozen,inner_table,evidence=choose_calibration(algorithm,device,seed,params,
                x_train,y_train,groups_train,row_indices=train_idx,reserved_indices=test_idx,
                inner_folds=inner_folds,objective=operating_objective,
                row_context=treatment_kwargs["row_context"],policy=options.refinement_policy)
        else:
            frozen,inner_table=learn_operating_policy(x_train,y_train,groups_train,
                row_indices=train_idx,reserved_indices=test_idx,n_splits=inner_folds,objective=operating_objective,
                fit=lambda a,b,c:fit_policy(algorithm,device,seed,params,a,b,c,inner_folds,mode,**treatment_kwargs))
    spinner.update(f"{label} · fold {fold}/{folds} · ajustando")
    if mode=="spatial_sigmoid":
        estimator=fit_policy(algorithm,device,seed,params,x_train,y_train,groups_train,inner_folds,mode,**treatment_kwargs)
    else:
        estimator=_fit_estimator(algorithm,device,seed,params,x_train,y_train,groups_train,inner_folds,
            strict_spatial=scientific_fold is not None,**treatment_kwargs)
    return estimator,frozen,inner_table,evidence
