from sklearn.ensemble import ExtraTreesClassifier

from lithiumscope.resources.manager import cpu_worker_budget, worker_limit


def create_model(random_seed: int = 42, **params):
    defaults = {
        "n_estimators": 500,
        "class_weight": "balanced",
        "random_state": random_seed,
        "n_jobs": cpu_worker_budget(),
    }
    defaults.update(params)
    defaults["n_jobs"]=worker_limit(defaults["n_jobs"])
    return ExtraTreesClassifier(**defaults)


def optuna_space(trial) -> dict:
    return {
        "n_estimators": trial.suggest_int("n_estimators", 250, 800),
        "max_depth": trial.suggest_categorical(
            "max_depth",
            [None, 8, 12, 16, 24],
        ),
        "min_samples_leaf": trial.suggest_int(
            "min_samples_leaf",
            1,
            8,
        ),
        "max_features": trial.suggest_categorical(
            "max_features",
            ["sqrt", "log2", 0.5, 1.0],
        ),
    }


def optuna_space_regularized_v2(trial, *, include_class_weight=True) -> dict:
    """Class-balance diagnostic available to Extra Trees as well as RF."""
    params = {
        "n_estimators": trial.suggest_int("n_estimators", 250, 650),
        "max_depth": trial.suggest_categorical(
            "max_depth", [6, 8, 10, 12]
        ),
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 6, 16),
        "max_features": trial.suggest_categorical(
            "max_features", ["sqrt", "log2", 0.5]
        ),
    }
    if include_class_weight:
        params["class_weight"]=trial.suggest_categorical("class_weight",[None,"balanced"])
    return params
