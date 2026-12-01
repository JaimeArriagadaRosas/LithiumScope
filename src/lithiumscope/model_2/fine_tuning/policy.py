"""Explicit, bounded policy; never mutates the canonical training configuration."""
import math

FAMILIES=("random_forest","extra_trees")
PROFILE="m2_spatial_refinement_v1"


def validate_policy(cfg):
    p=dict(cfg["refinement"])
    if tuple(p["algorithms"])!=FAMILIES or type(p["trials"]) is not int or not 4<=p["trials"]<=12:
        raise ValueError("M2 refinement requires RF/ET and 4–12 trials per study")
    for key in ("ap_lift_weight","gap_penalty","stability_penalty","calibration_min_brier_gain",
                "calibration_max_auc_loss","calibration_max_ap_loss","calibration_max_ba_loss",
                "target_auc","target_ap","target_gap"):
        v=p[key]
        if isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) or not 0<=v<=1:
            raise ValueError("Invalid refinement policy: "+key)
    if type(p["bootstrap_repetitions"]) is not int or not 100<=p["bootstrap_repetitions"]<=500:
        raise ValueError("Invalid paired uncertainty budget")
    return p


def effective_optimization(original,policy):
    return {**original,"refinement_policy":policy,"n_trials":policy["trials"],
        "per_algorithm_trials":{a:policy["trials"] for a in FAMILIES},
        "pruning":{**original["pruning"],"enabled":False},
        "operating_threshold_objective":"balanced_accuracy"}


def search_space(trial):
    return {"n_estimators":trial.suggest_int("n_estimators",200,450,step=50),
        "max_depth":trial.suggest_int("max_depth",3,8),
        "min_samples_leaf":trial.suggest_int("min_samples_leaf",10,35,step=5),
        "min_samples_split":trial.suggest_int("min_samples_split",20,60,step=10),
        "max_features":trial.suggest_categorical("max_features",["log2","sqrt",.10,.20,.35]),
        "population_treatment":trial.suggest_categorical("population_treatment",["reference","site_group_weighted"]),
        "spectral_treatment":trial.suggest_categorical("spectral_treatment",["v4","v4_deduplicated"])}
