"""Shared presentation of training and refinement outcomes."""
from __future__ import annotations


def print_outcome(outcome, model_name: str) -> None:
    print(f"\n{model_name} completado.")
    print(f"Resultados: {outcome.run_dir}")
    if outcome.winner:
        print(f"Ganador candidato de esta ejecución: {outcome.winner}")
        print(
            "El modelo activo no se reemplaza durante el entrenamiento. "
            "Evalúe el candidato desde Métricas y resultados."
        )
    if outcome.failed:
        print("Algoritmos omitidos/fallidos: " + ", ".join(outcome.failed))
    if outcome.ranking.empty:
        return

    allowed = {
        "rank",
        "label",
        "rmse_mean",
        "mae_mean",
        "r2_mean",
        "roc_auc_mean",
        "average_precision_mean",
        "balanced_accuracy_mean",
        "status",
    }
    columns = [column for column in outcome.ranking.columns if column in allowed]
    print("\nRanking:")
    print(outcome.ranking[columns].to_string(index=False))
