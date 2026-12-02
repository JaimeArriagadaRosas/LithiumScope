from __future__ import annotations

from lithiumscope.core.scientific.evaluation.candidate_evidence import eligible_rows

from pathlib import Path
import json

import pandas as pd

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.resources.detection.device import DeviceInfo
from lithiumscope.core.logging.session import get_logger
from lithiumscope.core.reproducibility import set_global_seed
from lithiumscope.core.execution.context import RunContext
from lithiumscope.core.states import RunState
from lithiumscope.model_2.evaluation.plots import save_competition_chart
from lithiumscope.model_2.training.postprocess import finalize_reports
from lithiumscope.reporting.exports.dashboard import build_dashboard
from lithiumscope.results.organization.thematic_exports import export_thematic
from lithiumscope.runtime.graceful_shutdown import get_shutdown_manager

from lithiumscope.model_2.training.execution.contracts import CompetitionOutcome, CompetitionOptions, CandidateEvidence
from lithiumscope.model_2.evaluation.artifacts import competition_workbook_sheets
from lithiumscope.model_2.evaluation.selection import rank_candidates

from lithiumscope.model_2.training.execution.scientific_data import prepare_scientific_data
from lithiumscope.model_2.training.execution.scientific_manifests import prepare_scientific_manifests
from lithiumscope.model_2.training.execution.candidate_evaluation import evaluate_candidates
from lithiumscope.model_2.training.execution.winner_finalization import finalize_winner

logger = get_logger("model_2.competition")


def run_model_2_competition(
    manifest_path: Path,
    device: DeviceInfo,
    *,refinement=None,
) -> CompetitionOutcome:
    cfg = load_config("model_2")
    if not cfg["training"].get("expansion", {}).get("enabled", False):
        frozen_path = PROJECT_ROOT / str(cfg["training"]["manifest_path"])
        if Path(manifest_path).resolve() != frozen_path.resolve():
            raise ValueError(
                "M2 historical-only mode requires the frozen 706-row manifest"
            )
    from lithiumscope.model_2.validation.configuration import validate_canonical_config
    effective_config=validate_canonical_config(cfg)
    from lithiumscope.model_2.training.preprocessing.population_treatment import PROFILE
    targeted=cfg["optimization"].get("treatment_search_profile")==PROFILE
    prepared = None
    closure=None
    original_manifest = manifest_path
    if cfg["training"].get("targeted_preparation",{}).get("enabled"):
        if targeted:
            from lithiumscope.model_2.preparation.targeted.evidence import require_ready
            from lithiumscope.model_2.training.preprocessing.closure_contract import verify_closure
            prepared=require_ready(original_manifest,cfg)
            closure=verify_closure(prepared)
        else:
            from lithiumscope.model_2.preparation.targeted.runner import ensure_training_data
            prepared=ensure_training_data(original_manifest,cfg)
        manifest_path=prepared/"prepared_manifest.csv"
        print("[OK] Datos M2 listos; continuando entrenamiento.",flush=True)
    if refinement is not None:
        from lithiumscope.model_2.fine_tuning.execution import bind_refinement
        if not targeted or prepared is None or closure is None:
            raise ValueError("Refinement requires the reviewed prepared M2 cohort")
        refinement=bind_refinement(refinement,prepared,cfg,closure)
    app_cfg = load_config("app")
    algorithms = list(refinement["policy"]["algorithms"] if refinement is not None else cfg["model"]["algorithms"])
    seed = int(cfg["model"]["random_seed"])
    set_global_seed(
        seed,
        deterministic_torch=bool(
            app_cfg.get("reproducibility", {}).get("deterministic_torch", False)
        ),
    )

    lithium_column = str(cfg["training"]["lithium_column"])
    spatial_group_column = str(
        cfg["training"].get("spatial_group_column", "spatial_group")
    )
    requested_folds = int(cfg["validation"].get("folds", 5))
    q = float(cfg["model"]["high_lithium_quantile"])
    fixed_threshold = cfg["model"].get("fixed_threshold_ppm")
    optimization_cfg = dict(cfg.get("optimization", {}))
    decision = cfg.get("decision_threshold", {})
    if decision.get("policy") == "grouped_development_oof":
        optimization_cfg["operating_threshold_objective"] = decision.get("objective", "balanced_accuracy")
    else:
        raise ValueError("Canonical M2 requires grouped development operating thresholds")
    inner_folds = int(cfg["validation"].get("inner_folds", 3))
    if refinement is not None:
        from lithiumscope.model_2.fine_tuning.execution import refine_options
        optimization_cfg=refine_options(optimization_cfg,refinement)

    from lithiumscope.model_2.preparation.features.v4_inputs import (
        build_scientific_training_signature,
    )
    if targeted:
        if closure is None:
            raise ValueError("Targeted M2 training requires prepared data and reviewed closure")
        from lithiumscope.core.execution.resume import build_training_signature
        signature=build_training_signature("model_2",prepared/"training_v4_170.csv",("app","model_2"))
    else:
        signature=build_scientific_training_signature(original_manifest,cfg)
    if prepared is not None:
        from lithiumscope.core.reproducibility.hashing import file_sha256
        from lithiumscope.core.reproducibility import canonical_json_hash
        signature=canonical_json_hash({"original":signature,"prepared":file_sha256(prepared/"manifest.json"),
                                        **({"closure":closure} if targeted else {}),
                                        **({"refinement":refinement} if refinement is not None else {})})
    context = RunContext.create(
        "model_2",
        training_signature=signature,
        resume=True,
    )

    title="FINE-TUNING MODELO 2" if refinement is not None else "ENTRENAMIENTO MODELO 2"
    print("\n"+"="*76+f"\nLITHIUMSCOPE | {title}\n"+"="*76)
    print(f"Entrenamiento: {context.run_id}")
    logger.info("M2 competition started: %s", context.run_id)

    if context.resumed and context.tracker.state == RunState.COMPLETED:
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
    (context.manifests/"effective_configuration.json").write_text(json.dumps(effective_config,indent=2),encoding="utf-8")
    get_shutdown_manager().register_cleanup(context.tracker.cancel_if_active)

    from contextlib import nullcontext
    if refinement is not None:
        from lithiumscope.model_2.fine_tuning.execution import refinement_state_guard
        guard=refinement_state_guard(context)
    else:
        guard=nullcontext()
    with guard:
        data = prepare_scientific_data(cfg, context, fixed_threshold, lithium_column, manifest_path, q, requested_folds, seed, spatial_group_column,prepared=prepared)
        options = CompetitionOptions(fixed_threshold, inner_folds, lithium_column, manifest_path, optimization_cfg, q, seed)
        if targeted:
            from lithiumscope.results.atomic_exports import write_json
            from lithiumscope.model_2.training.execution.training_console import show_plan
            write_json(context.manifests/"approved_treatment_policy.json",closure)
            show_plan(data,algorithms,optimization_cfg,inner_folds,closure)
        if refinement is not None:
            from lithiumscope.model_2.fine_tuning.execution import prepare_refinement
            prepare_refinement(context,refinement,data,manifest_path,optimization_cfg)

        from lithiumscope.model_2.eda.pipeline import record_training_eda
        if prepared is None:
            record_training_eda(manifest_path, data.frame, cfg, data.scientific_folds, data.quality_mask, context)
        else:
            context.tracker.event("prepared_data_reused",preparation_id=prepared.name)
            (context.manifests/"targeted_preparation.json").write_bytes((prepared/"manifest.json").read_bytes())
        manifests = prepare_scientific_manifests(context, data, options)
        baseline = manifests.baseline
        y = data.y

        rows: list[dict] = [baseline[0]]
        results: dict[str, object] = {}
        failed: list[str] = []

        evidence = CandidateEvidence(results, rows, failed)
        evaluate_candidates(algorithms, context, device, data, manifests, options, evidence)

        ranking, candidates = rank_candidates(rows)
        if targeted:
            from lithiumscope.model_2.training.execution.training_console import show_ranking
            show_ranking(candidates)
            from lithiumscope.model_2.training.optimization.treatment_evidence import collect_trials
            from lithiumscope.model_2.evaluation.prepared_diagnostics import export_prepared_diagnostics
            try:
                collect_trials(context)
                export_prepared_diagnostics(context,data,results,lithium_column)
            except Exception as exc:
                logger.exception("M2 treatment diagnostic export incomplete")
                context.tracker.event("targeted_diagnostics_incomplete",reason=str(exc))
                print(f"[AVISO] Diagnóstico complementario: {exc}",flush=True)
        if results:
            # All three reports are repairable from saved OOF without retraining.
            # Preserve a long-running competition even when one report needs repair,
            # but never hide the reason or mark the report as successful.
            evidence_status=finalize_reports(
                manifest_path,context.tables,context.tables,
            )
            per_report=evidence_status.get("reports",{})
            context.tracker.event(
                "scientific_postprocessing_complete",
                status=evidence_status["state"],
                report_statuses={
                    name:details.get("state")
                    for name,details in per_report.items()
                },
                recovery_command=evidence_status.get("recovery_command"),
            )
            triple=per_report.get("three_zone",{})
            if triple.get("state")=="complete":
                arms=triple["result"]["summary"]["arms"]
                ranking["three_zone_top1_accuracy"]=ranking["algorithm"].map({
                    name:float(value["top1_accuracy"])
                    for name,value in arms.items()
                })
                print("Priorizacion de tres zonas por algoritmo:",flush=True)
                for name,value in arms.items():
                    print(f"  {name}: {value['top1_accuracy']:.2%}",flush=True)
            if evidence_status["state"]!="complete":
                print(
                    "ATENCION: evidencias complementarias incompletas; "
                    "los modelos y checkpoints quedan conservados. "
                    "Consultar evidence_report_status.json para recuperar "
                    "SIN reentrenar.",flush=True
                )
            else:
                print("Reportes del release previo, QA cientifica y tres zonas: OK",
                      flush=True)
        ranking.to_csv(
            context.tables / "competition_ranking.csv",
            index=False,
        )

        if refinement is not None and (set(candidates.algorithm)!=set(algorithms) or evidence_status["state"]!="complete"):
            export_thematic(context.exports,context.tables.glob("*.csv"),scope="training", strict=False)
            context.tracker.set_state(RunState.PARTIAL,failed_algorithms=failed,reason="Incomplete paired refinement evidence")
            return CompetitionOutcome(context.root,ranking,None,[],failed)
        if candidates.empty:
            logger.error("No eligible M2 candidate: %s", context.run_id)
            export_thematic(
                context.exports, context.tables.glob("*.csv"),
                existing=competition_workbook_sheets(ranking, results, y, baseline, context.tables), scope="training", strict=False,
            )
            build_dashboard(context.root, "LithiumScope — Modelo 2")
            context.tracker.set_state(
                RunState.FAILED,
                failure="No trainable algorithm completed successfully.",
            )
            return CompetitionOutcome(context.root, ranking, None, [], failed)

        save_competition_chart(
            candidates,
            context.figures / "competition_roc_auc.png",
        )

        refinement_report=None
        if refinement is not None:
            from lithiumscope.model_2.fine_tuning.execution import compare
            refinement_report=compare(context,refinement,data,manifest_path,candidates,cfg)
        return finalize_winner(cfg, context, device, data, manifests, options, evidence, ranking, candidates,
            **({"refinement_report":refinement_report} if refinement_report is not None else {}))
