"""Versioned M2 tuning policies, independent across all six competitors.

Profile changes are part of the config/run signature and must never reuse
incompatible existing Optuna study distributions.
"""
from __future__ import annotations

from lithiumscope.model_2.training.algorithms import extra_trees, random_forest


def parameter_space_for(algorithm: str, spec, optimization: dict):
    if optimization.get("refinement_policy") is not None:
        from lithiumscope.model_2.fine_tuning.policy import FAMILIES,search_space
        if algorithm not in FAMILIES:
            raise ValueError("Family outside approved M2 refinement")
        return search_space
    rf_profile = str(optimization.get("random_forest_search_profile", "legacy"))
    et_profile = str(optimization.get("extra_trees_search_profile", "legacy"))
    if rf_profile not in {"legacy", "regularized_v2", "regularized_v3"}:
        raise ValueError(f"Unknown model_2 random forest search profile: {rf_profile}")
    if et_profile not in {"legacy", "regularized_v2"}:
        raise ValueError(f"Unknown model_2 extra trees search profile: {et_profile}")
    profile=optimization.get("treatment_search_profile","legacy")
    if profile!="legacy":
        from lithiumscope.model_2.training.preprocessing.spectral_treatment import PROFILE, refinement_search_space
        from lithiumscope.model_2.training.preprocessing.population_treatment import PROFILE as TARGETED
        if profile not in {PROFILE,TARGETED}:
            raise ValueError("Unknown M2 treatment search profile")
        # Preserve the proven regularized tree ranges with class-balance choice.
        base=(random_forest.optuna_space_regularized_v3 if algorithm=="random_forest" else
              extra_trees.optuna_space_regularized_v2 if algorithm=="extra_trees" else spec.module.optuna_space)
        if profile==TARGETED:
            from functools import partial
            if algorithm in {"random_forest","extra_trees"}:
                base=partial(base,include_class_weight=False)
            return refinement_search_space(algorithm,base,targeted=True)
        return refinement_search_space(algorithm,base)
    if algorithm == "random_forest":
        if rf_profile == "regularized_v3":
            return random_forest.optuna_space_regularized_v3
        if rf_profile == "regularized_v2":
            return random_forest.optuna_space_regularized
    if algorithm == "extra_trees" and et_profile == "regularized_v2":
        return extra_trees.optuna_space_regularized_v2
    return spec.module.optuna_space
