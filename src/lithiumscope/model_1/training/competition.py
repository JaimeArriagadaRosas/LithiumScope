from __future__ import annotations

from lithiumscope.core.scientific.evaluation.candidate_evidence import eligible_rows

from pathlib import Path

import pandas as pd

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.resources.detection.device import DeviceInfo
from lithiumscope.core.logging.session import get_logger
from lithiumscope.core.reproducibility import set_global_seed
from lithiumscope.core.execution.context import RunContext
from lithiumscope.core.execution.resume import build_training_signature
from lithiumscope.core.states import RunState
from lithiumscope.datasets.provenance.manifest import build_tabular_manifest, write_manifest
from lithiumscope.model_1.evaluation.artifacts import save_dataset_artifacts
from lithiumscope.model_1.evaluation.baseline import evaluate_baselines
from lithiumscope.model_1.preparation.training_data import prepare_training_data
from lithiumscope.model_1.validation.training_preflight import run_model_1_preflight
from lithiumscope.runtime.graceful_shutdown import get_shutdown_manager
from lithiumscope.model_1.training.execution.candidate_evaluation import evaluate_candidates
from lithiumscope.model_1.training.execution.winner_finalization import CompetitionOutcome, finalize_winner

logger = get_logger("model_1.competition")






def _target_experiments(
    algorithms: list[str],
    config: dict,
) -> list[tuple[str, str, str]]:
    configured = config.get(
        "competition",
        {},
    ).get(
        "target_transforms",
        {
            "identity": "all",
        },
    )
    experiments: list[
        tuple[str, str, str]
    ] = []
    for target_transform, selected in (
        configured.items()
    ):
        if selected == "all":
            selected_algorithms = set(
                algorithms
            )
        else:
            selected_algorithms = {
                str(value)
                for value in selected
            }
        for algorithm in algorithms:
            if (
                algorithm
                not in selected_algorithms
            ):
                continue
            variant_id = (
                f"{algorithm}__"
                f"{target_transform}"
            )
            experiments.append(
                (
                    variant_id,
                    algorithm,
                    str(target_transform),
                )
            )
    return experiments






def run_model_1_competition(dataset_path: Path, device: DeviceInfo, *, reference_phase=False, candidate_refinement=False) -> CompetitionOutcome:
    from lithiumscope.model_1.preparation.research_guard import require_training_source
    require_training_source(dataset_path)
    config = load_config("model_1")
    app_config = load_config("app")
    refinement = None
    if candidate_refinement:
        from lithiumscope.model_1.fine_tuning.reference_inputs.parameter_recovery import load_candidate_refinement
        refinement = load_candidate_refinement(dataset_path)
    algorithms = list(refinement["families"] if refinement else config["model"]["algorithms"])
    experiments = _target_experiments(
        algorithms,
        config,
    )
    if refinement and refinement.get("domain_refinement"):
        experiments = [("xgboost__academic_domain", "xgboost", "identity")]
    elif refinement and refinement.get("rmse_refinement"):
        experiments = [(variant, "xgboost", "identity") for variant in refinement["rmse_refinement"]["strategies"]]
    elif refinement and refinement.get("tail_refinement"):
        experiments = [(variant, "xgboost", "identity") for variant in refinement["tail_refinement"]["strategies"]]
    seed = int(config["validation"]["random_seed"])
    set_global_seed(
        seed,
        deterministic_torch=bool(
            app_config.get("reproducibility", {}).get("deterministic_torch", False)
        ),
    )

    signature = build_training_signature(
        "model_1",
        dataset_path,
        ("app", "model_1"),
    )
    reduced = bool(candidate_refinement or (reference_phase and config.get("reduced_training", {}).get("enabled", False)))
    if reduced:
        from lithiumscope.model_1.training.execution.reduced_protocol import effective_config, POLICY
        from lithiumscope.core.reproducibility import canonical_json_hash
        config = effective_config(config)
        signature = canonical_json_hash({"training_signature": signature, "protocol": POLICY, **({"refinement": refinement} if refinement else {})})
        if refinement:
            config["candidate_refinement"] = refinement
            config["model"]["algorithms"] = algorithms
            config["optimization"]["per_algorithm_trials"] = refinement["families"]
            config["robustness"]["physical_scenarios_enabled"] = False
            if refinement.get("tail_refinement"):
                config["optimization"]["pruning"]["enabled"] = False
    prepared = None
    if refinement:
        # Bind run selection to the same matrices and runtime as fold checkpoints.
        from lithiumscope.core.reproducibility.checkpoint_identity import evaluation_inputs
        from lithiumscope.model_1.validation.spatial import materialize_regression_splits
        from lithiumscope.model_1.fine_tuning.reference_inputs.parameter_recovery import verify_candidate_population
        config["reduced_training"].update(active=True, selected_target=None)
        print("Verificando población y firma de reanudación del candidato...")
        prepared = prepare_training_data(dataset_path, model_family="common", reduced_domain=True)
        prepared.outer_splits, prepared.validation_strategy = materialize_regression_splits(
            prepared.x, prepared.y, None, int(config["validation"]["outer_folds"]), seed,
            require_groups=False)
        verify_candidate_population(prepared, config)
        if refinement.get("domain_refinement"):
            from lithiumscope.model_1.fine_tuning.academic.domain_refinement import restrict_population
            prepared = restrict_population(prepared, refinement["domain_refinement"])
        inputs = evaluation_inputs(x=prepared.x, y=prepared.y, groups=prepared.groups,
            splits=prepared.outer_splits, policy={"config": config, "schema": prepared.schema,
            "device": device, "strategy": prepared.validation_strategy, "experiments": experiments})
        signature = canonical_json_hash({"training_signature": signature,
                                         "refinement_resume_contract": inputs})
    references = None
    reference_evidence = None
    if reference_phase and not reduced:
        from lithiumscope.model_1.training.execution.reference_preflight import prepare_reference_phase
        from lithiumscope.core.reproducibility import canonical_json_hash
        prepared, references, reference_evidence = prepare_reference_phase(dataset_path, config)
        signature = canonical_json_hash({"training_signature": signature, "phase5": reference_evidence})
    context = RunContext.create(
        "model_1",
        training_signature=signature,
        resume=True,
    )

    print("\n=== MODELO 1 · COMPETENCIA DE ALGORITMOS ===")
    print(f"Entrenamiento: {context.run_id}")
    logger.info("M1_COMPETITION_STARTED run=%s candidates=%d", context.run_id, len(experiments))

    if context.resumed and context.tracker.state == RunState.COMPLETED:
        if reduced:
            from lithiumscope.model_1.training.execution.reduced_protocol import verify_completed_reduced
            verify_completed_reduced(context)
        elif reference_phase:
            from lithiumscope.model_1.training.execution.reference_preflight import verify_completed_reference
            verify_completed_reference(context, reference_evidence)
        ranking_path = context.tables / "competition_ranking.csv"
        ranking = pd.read_csv(ranking_path) if ranking_path.exists() else pd.DataFrame()
        summary = context.tracker.payload.get("summary", {})
        winner = summary.get("winner")
        successful = (
            ranking[
                eligible_rows(ranking)
                & (ranking.get("is_baseline") != True)  # noqa: E712
            ]["algorithm"].astype(str).tolist()
            if not ranking.empty
            else []
        )
        print("↻ Entrenamiento compatible ya completado; se reutiliza sin regenerar modelos.")
        print(f"Resultados: {context.root}")
        return CompetitionOutcome(context.root, ranking, winner, successful, [])

    if context.resumed:
        print(f"↻ Reanudando entrenamiento compatible: {context.run_id}")
        context.tracker.event(
            "run_resumed",
            previous_state=context.tracker.state.value,
        )
    context.tracker.set_state(RunState.RUNNING)
    context.tracker.attach_summary(compact_tables=True, **({"refinement_source": refinement["source_run"]} if refinement else {}))
    get_shutdown_manager().register_cleanup(context.tracker.cancel_if_active)
    if prepared is None:
        print("Preparando dataset común...")
        prepared = (prepare_training_data(dataset_path, model_family="common", reduced_domain=True)
                    if reduced else prepare_training_data(dataset_path, model_family="common"))
    if reduced:
        from lithiumscope.model_1.validation.reference_checkpoint import verify_inference_parity
        verify_inference_parity(prepared)
    save_dataset_artifacts(prepared, context)
    preflight = run_model_1_preflight(
        prepared,
        config,
        context,
    )

    if refinement:
        from lithiumscope.model_1.fine_tuning.reference_inputs.parameter_recovery import verify_candidate_population
        from lithiumscope.model_1.training.execution.reduced_protocol import reuse_reviewed_treatment
        if refinement.get("domain_refinement"):
            from lithiumscope.model_1.fine_tuning.academic.domain_comparison import record_domain_diagnostic
            record_domain_diagnostic(prepared, config, context)
            config = reuse_reviewed_treatment(config, context, prepared=prepared)
        else:
            verify_candidate_population(prepared, config)
            config = reuse_reviewed_treatment(config, context)
    elif reduced:
        from lithiumscope.model_1.training.execution.reduced_protocol import screen_treatments
        config = screen_treatments(prepared, config, device, context)
    elif reference_phase:
        from lithiumscope.model_1.training.execution.reference_preflight import attach_reference_evidence
        attach_reference_evidence(context, prepared, reference_evidence)
    else:
        from lithiumscope.model_1.eda.pipeline import record_training_eda
        record_training_eda(dataset_path, prepared, config, context)
    dataset_manifest = build_tabular_manifest(
        dataset_path,
        dataset_name="model_1_training",
        model_group="model_1",
        stage="processed_training_input",
        frame=prepared.frame,
        metadata={
            "raw_rows": len(prepared.raw_frame),
            "processed_rows": len(prepared.frame),
            "target": prepared.target,
            **({"target_domain_ppm": list(prepared.target_domain),
                "selected_cohort_target": config["reduced_training"]["selected_target"]} if reduced else {}),
        },
    )
    manifest_path = write_manifest(
        dataset_manifest,
        context.manifests / "dataset_manifest.json",
    )
    context.tracker.attach_summary(dataset_sha256=dataset_manifest.source_sha256)

    baseline = evaluate_baselines(prepared, config)
    baseline[1].to_csv(context.tables / "baseline_fold_metrics.csv", index=False)
    baseline[2].to_csv(context.tables / "baseline_oof_predictions.csv", index=False)
    rows: list[dict] = list(baseline[0])
    results: dict[str, tuple] = {}
    failed: list[str] = []

    if refinement and refinement.get("rmse_refinement") and not refinement.get("domain_refinement"):
        from lithiumscope.model_1.fine_tuning.diagnostics.rmse_diagnostics import record_control_diagnostics
        record_control_diagnostics(prepared, config, context)
    evaluate_candidates(config, context, device, experiments, failed, prepared, results, rows)
    if refinement and refinement.get("domain_refinement"):
        from lithiumscope.model_1.fine_tuning.academic.domain_comparison import record_academic_comparison
        record_academic_comparison(prepared, config, context, results, rows)
    elif refinement and refinement.get("rmse_refinement"):
        from lithiumscope.model_1.fine_tuning.diagnostics.rmse_diagnostics import record_rmse_comparison
        record_rmse_comparison(prepared, config, context, results, rows)
    elif refinement and refinement.get("tail_refinement"):
        from lithiumscope.model_1.evaluation.artifacts import record_weight_comparison
        record_weight_comparison(prepared, config, context, results, rows)

    return finalize_winner(baseline, config, context, dataset_manifest, device, failed, manifest_path, preflight, prepared, results, rows, seed, references=references)
