"""Select the eligible candidate, freeze the final fit and publish its evidence."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from lithiumscope.core.paths import project_relative_path

import numpy as np
import pandas as pd

from lithiumscope.core.scientific.candidate_evidence import eligible_rows
from lithiumscope.core.scientific.training_diagnostics import save_oof_diagnostics
from lithiumscope.core.states import RunState
from lithiumscope.core.logging.session import get_logger
from lithiumscope.model_1.evaluation.artifacts import competition_workbook_sheets
from lithiumscope.model_1.evaluation.selection import baseline_eligibility, rank_candidates
from lithiumscope.model_1.evaluation.importance import save_feature_importance
from lithiumscope.model_1.evaluation.plots import save_competition_chart
from lithiumscope.model_1.schema import applicability_profile
from lithiumscope.model_1.training.factory import build_pipeline
from lithiumscope.persistence.save_model import save_model_bundle
from lithiumscope.results.dashboard import build_dashboard
from lithiumscope.results.excel_exporter import export_csv_workbook

logger = get_logger("model_1.competition")


@dataclass
class CompetitionOutcome:
    run_dir: Path
    ranking: pd.DataFrame
    winner: str | None
    successful: list[str]
    failed: list[str]



def finalize_winner(baseline, config, context, dataset_manifest, device, failed, manifest_path, preflight, prepared, results, rows, seed, *, references=None):
    ranking = baseline_eligibility(rank_candidates(rows), preflight_ok=preflight.get("status") == "pass",
        minimum_gain=float(config.get("baseline",{}).get("minimum_rmse_gain_ppm",0.0)))
    policy = config.get("competition", {}).get("development_gate")
    if policy is not None:
        from lithiumscope.model_1.evaluation.development_gate import apply_development_gate
        ranking = apply_development_gate(ranking, prepared, results, baseline[2], policy)
    if references is not None:
        from lithiumscope.model_1.evaluation.reference_gate import apply_reference_gate
        from lithiumscope.results.atomic_exports import write_json
        ranking, report = apply_reference_gate(ranking, prepared, results, references)
        write_json(context.manifests / "phase5_reference_gate.json", report)
        context.tracker.event("phase5_reference_gate_completed",
                              eligible=int(ranking.scientific_candidate_eligible.sum()))
    reduced = config.get("reduced_training", {}).get("active", False)
    if reduced:
        settings = config["reduced_training"]
        ranking["academic_target_met"] = (~ranking.is_baseline.eq(True) &
            ranking.rmse_mean.le(settings["academic_rmse_target"]) & ranking.r2_mean.ge(settings["academic_r2_target"]))
    ranking.to_csv(context.tables / "competition_ranking.csv", index=False)
    successful = ranking[
        eligible_rows(ranking)
        & (ranking["is_baseline"] != True)  # noqa: E712
    ].copy()

    relative_winner = str(successful.iloc[0]["algorithm"]) if not successful.empty else None
    eligible = successful.loc[successful.scientific_candidate_eligible]
    if reduced:
        eligible = eligible.sort_values(["academic_target_met", "rmse_mean", "mae_mean", "r2_mean"], ascending=[False, True, True, False])
    if eligible.empty:
        logger.warning("M1_NO_ELIGIBLE_CANDIDATE run=%s", context.run_id)
        export_csv_workbook(
            context.exports / "model_1_results.xlsx",
            list(context.tables.glob("*.csv")) + list((context.root / "scientific_diagnostics").glob("*.csv")),
            existing=competition_workbook_sheets(prepared, ranking, results, baseline), strict=False,
        )
        build_dashboard(context.root, "LithiumScope — Modelo 1")
        context.tracker.set_state(
            RunState.PARTIAL if relative_winner else RunState.FAILED,
            relative_winner=relative_winner,
            failure="No candidate satisfies predeclared development eligibility criteria.",
        )
        return CompetitionOutcome(context.root, ranking, None, successful.algorithm.astype(str).tolist(), failed)

    save_competition_chart(
        successful,
        context.figures / "competition_rmse.png",
    )
    winner_variant = str(
        eligible.iloc[0]["algorithm"]
    )
    winner_result, winner_prepared = (
        results[winner_variant]
    )
    winner_algorithm = (
        winner_result.algorithm
    )
    winner_transform = (
        winner_result.target_transform
    )
    final_estimator = build_pipeline(
        winner_algorithm,
        device,
        seed,
        winner_prepared.schema,
        winner_result.final_params,
        final_fit=True,
        target_transform=winner_transform,
    )

    print(
        f"\n🏆 Ganador provisional: "
        f"{winner_result.label}"
    )
    print("Entrenando ganador con la población seleccionada..." if reduced else "Entrenando ganador con todas las muestras disponibles...")
    from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator, early_stopping_evidence
    from lithiumscope.persistence.final_fit_contract import freeze_final_fit
    from lithiumscope.core.pipeline_audit import stable_source_row_id
    fit_x, fit_y, fit_groups = winner_prepared.x, winner_prepared.y, winner_prepared.groups
    reduced_evidence = {}
    if reduced:
        from lithiumscope.model_1.training.execution.reduced_protocol import final_training_inputs
        fit_x, fit_y, fit_groups, reduced_evidence = final_training_inputs(
            winner_prepared, config, device, context, winner_result, seed, eligible.iloc[0]["academic_target_met"])
    fit_contract=freeze_final_fit(x=fit_x,y=fit_y,groups=fit_groups,
        row_ids=[stable_source_row_id(dataset_manifest.source_sha256,idx) for idx in fit_x.index],
        dataset_sha256=dataset_manifest.source_sha256,
        training_signature=context.tracker.payload.get("summary",{}).get("training_signature"),
        params=winner_result.final_params,
        policy={"algorithm":winner_algorithm,"target_transform":winner_transform,
                "schema":vars(winner_prepared.schema),"scope":"development_only", **reduced_evidence})
    fit_regression_estimator(final_estimator, fit_x, fit_y, fit_groups)
    tabnet_evidence=early_stopping_evidence(final_estimator)
    treatment_evidence=getattr(final_estimator,"treatment_evidence_",None)
    if treatment_evidence is not None:
        from lithiumscope.results.atomic_exports import write_json
        write_json(context.manifests/"winner_treatment.json",treatment_evidence)

    save_feature_importance(
        final_estimator,
        context.tables / "winner_feature_importance.csv",
        context.figures / "winner_feature_importance.png",
    )

    diagnostic = save_oof_diagnostics(
        context.root / "scientific_diagnostics",
        winner_prepared.y.to_numpy(), winner_result.predictions,
        groups=winner_prepared.groups, kind="regression", seed=seed,
    )
    context.tracker.attach_summary(scientific_diagnostics=diagnostic["metrics"])
    absolute_residuals = np.abs(
        winner_prepared.y.to_numpy() - winner_result.predictions
    )
    interval_q90 = float(np.quantile(absolute_residuals, 0.90))
    profile = applicability_profile(
        fit_x,
        winner_prepared.schema.numeric,
    )

    from lithiumscope.model_1.diagnostics.domain import fit_domain_profile
    domain_profile = fit_domain_profile(fit_x, winner_prepared.schema.numeric,
                                        winner_prepared.schema.categorical)
    metadata = {
        "model_group": "model_1",
        "algorithm": winner_algorithm,
        "variant_id": winner_variant,
        "target_transform": winner_transform,
        "treatment_policy":winner_result.final_params.get("treatment_policy"),
        "effective_target_transform":(treatment_evidence or {}).get("target_transform",winner_transform),
        "treatment_evidence":treatment_evidence,
        "label": winner_result.label,
        "samples": len(fit_y),
        **reduced_evidence,
        "metrics": winner_result.overall_metrics,
        "competition_primary_metric": "rmse_mean",
        "tabnet_early_stopping": tabnet_evidence,
        "relative_winner": relative_winner,
        "baseline_policy": str(eligible.iloc[0]["baseline_policy"]),
        "rmse_gain_over_best_baseline":float(eligible.iloc[0]["rmse_gain_over_best_baseline"]),
        "experimental_only":True,
        "development_gate_policy": policy,
        "development_gate_pass": bool(eligible.iloc[0].get("development_gate_pass", False)),
        "phase5_reference_gate_pass": bool(eligible.iloc[0].get("reference_gate_pass", False)),
        "final_fit_contract_sha256":fit_contract["identity_sha256"],
        "release_gate":{"pass":False,"reason":"no_independent_external_holdout"},
        "winner_rule": (
            ("prefer both academic targets; " if reduced else "") +
            "lowest mean outer-CV RMSE across algorithm/target variants; "
            "tie-break MAE then R2"
        ),
        "ranking": successful.to_dict(orient="records"),
        "run_id": context.run_id,
        "device": device.accelerator,
        "device_name": device.name,
        "validation_strategy": (
            str(
                winner_result.fold_table[
                    "validation_strategy"
                ].iloc[0]
            )
            if (
                not winner_result.fold_table.empty
                and "validation_strategy"
                in winner_result.fold_table.columns
            )
            else "unknown"
        ),
        "spatial_groups": (
            int(winner_prepared.groups.nunique())
            if winner_prepared.groups is not None
            else 0
        ),
        "spatial_group_degrees": config["validation"].get(
            "spatial_group_degrees"
        ),
        "oof_absolute_residual_q90": interval_q90,
        "interval_interpretation": "empirical_oof_residual_reference_not_calibrated",
        "dataset_sha256": dataset_manifest.source_sha256,
        "git_commit": context.tracker.payload.get("runtime", {}).get("git_commit"),
        "preflight_status": preflight.get("status"),
        "preflight_manifest": project_relative_path(
            context.manifests / "model_1_preflight.json"
        ),
    }
    bundle = {
        "estimator": final_estimator,
        **reduced_evidence,
        "final_fit_contract":fit_contract,
        "experimental_only":True,
        "algorithm": winner_algorithm,
        "variant_id": winner_variant,
        "target_transform": winner_transform,
        "treatment_policy":winner_result.final_params.get("treatment_policy"),
        "effective_target_transform":(treatment_evidence or {}).get("target_transform",winner_transform),
        "treatment_evidence":treatment_evidence,
        "target": winner_prepared.target,
        "schema": winner_prepared.schema,
        "oof_absolute_residual_q90": interval_q90,
        "applicability_profile": profile,
        "multivariate_domain_profile": domain_profile,
    }
    model_path, metadata_path = save_model_bundle(
        "model_1",
        f"winner_{winner_variant}",
        bundle,
        metadata,
        run_id=context.run_id,
        dataset_manifest_path=manifest_path,
        feature_schema=winner_prepared.schema,
        config_name="model_1",
        activate=False,
        verification_probe=fit_x.iloc[np.unique(np.linspace(0,len(fit_x)-1,min(32,len(fit_x)),dtype=int))],
        config_snapshot_path=(context.manifests/"reduced_effective_config.yaml" if reduced
                              else context.config_snapshot/"model_1.yaml"),
    )

    export_csv_workbook(
        context.exports / "model_1_results.xlsx",
        list(context.tables.glob("*.csv")) + list((context.root / "scientific_diagnostics").glob("*.csv")),
        existing=competition_workbook_sheets(prepared, ranking, results, baseline), strict=False,
    )
    (context.exports / "winner.txt").write_text(
        (
            f"variant={winner_variant}\n"
            f"algorithm={winner_algorithm}\n"
            f"target_transform={winner_transform}\n"
            f"model={project_relative_path(model_path)}\n"
            f"metadata={project_relative_path(metadata_path)}\n"
        ),
        encoding="utf-8",
    )
    build_dashboard(
        context.root,
        "LithiumScope — Modelo 1 · Competencia",
    )

    logger.info("M1_WINNER_SAVED run=%s variant=%s", context.run_id, winner_variant)
    final_state = RunState.PARTIAL if failed or len(successful)!=len(results) else RunState.COMPLETED
    context.tracker.set_state(
        final_state,
        relative_winner=relative_winner,
        release_gate_pass=False,
        winner=winner_variant,
        winner_algorithm=winner_algorithm,
        target_transform=winner_transform,
        primary_metric="rmse_mean",
        primary_metric_value=float(eligible.iloc[0]["rmse_mean"]),
        model_path=project_relative_path(model_path),
        failed_algorithms=failed,
    )
    return CompetitionOutcome(
        context.root,
        ranking,
        winner_variant,
        successful.algorithm.astype(str).tolist(),
        failed,
    )
