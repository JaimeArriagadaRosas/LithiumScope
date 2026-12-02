"""Compact training presentation; counts reflect the existing trial budget."""
import numpy as np


def show_plan(data,algorithms,optimization,inner_folds,closure):
    budgets=[int(optimization.get("per_algorithm_trials",{}).get(a,optimization["n_trials"])) for a in algorithms]
    outer=len(data.scientific_folds)
    print(f"  Datos            : {len(data.x)} filas | {int(np.asarray(data.quality_mask).sum())} aptas TRAIN")
    print(f"  Grupos espaciales: {data.groups.nunique()} | {outer} folds exteriores x {inner_folds} internos")
    print(f"  Cierre verificado: {closure['closure_id']}")
    from lithiumscope.model_2.representation_names import spectral_name
    print(f"  Tratamientos     : referencia / sitio+grupo × {spectral_name('v4')} / {spectral_name('v4_deduplicated')}")
    print(f"  Competencia      : {len(algorithms)} familias | {sum(budgets)} trials por fold exterior")
    print(f"  Ajustes Optuna   : máximo exterior {sum(budgets)*outer*inner_folds}; final ganador {min(budgets)*inner_folds}-{max(budgets)*inner_folds}")
    print("  Sin matrices sintéticas ni repetición del laboratorio.\n"+"-"*76,flush=True)


def show_ranking(candidates):
    if candidates.empty:
        return
    columns=["rank","label","roc_auc_mean","average_precision_mean","balanced_accuracy_mean","gap_roc_auc_mean","brier_score_mean"]
    print("\nRANKING EXTERIOR | VALIDACIÓN ESPACIAL")
    print(candidates[[c for c in columns if c in candidates]].round(4).to_string(index=False),flush=True)
