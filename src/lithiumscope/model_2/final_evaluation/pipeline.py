"""Run the approved final M2 assessment from the two completed local campaigns."""
from pathlib import Path
import pandas as pd

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash,set_global_seed
from lithiumscope.core.execution.context import RunContext
from lithiumscope.core.states import RunState
from lithiumscope.core.execution.resume import build_training_signature
from lithiumscope.model_2.preparation.targeted.evidence import require_ready,read_json
from lithiumscope.model_2.training.preprocessing.closure_contract import verify_closure
from lithiumscope.model_2.training.execution.contracts import CompetitionOutcome,CompetitionOptions
from lithiumscope.model_2.training.execution.scientific_data import prepare_scientific_data
from lithiumscope.model_2.training.execution.scientific_manifests import prepare_scientific_manifests
from lithiumscope.model_2.fine_tuning.execution import refinement_state_guard
from lithiumscope.model_2.training.postprocess import finalize_reports
from lithiumscope.results.atomic_exports import write_json,write_table
from lithiumscope.results.organization.thematic_exports import export_thematic
from lithiumscope.reporting.exports.dashboard import build_dashboard
from .policy import validate_final_policy
from .reference import seal_inputs,verify_inputs
from .evaluation import evaluate_archived
from .decision import paired_reports
from .candidate import persist_selected


def _signature(prepared,inputs,policy):
    root=Path(__file__).parent
    files={p.name:file_sha256(p) for p in sorted(root.glob("*.py"))}
    files["prediction/predictor.py"]=file_sha256(root.parent/"prediction/predictor.py")
    files["prediction/spectral_contract.py"]=file_sha256(root.parent/"prediction/spectral_contract.py")
    return canonical_json_hash({"scope":"m2_final_evaluation","inputs":inputs,"policy":policy,"code":files,
        "base_signature":build_training_signature("model_2",prepared/"training_v4_170.csv",("app","model_2","model_2_fine_tuning"))})


def _completed(context):
    summary=context.tracker.payload["summary"]
    sealed=read_json(context.manifests/"final_evaluation_completion.json")
    if any(file_sha256(context.root/name)!=digest for name,digest in sealed["files"].items()):
        raise ValueError("Completed final evaluation evidence differs")
    model=summary.get("model_path")
    if model:
        path=Path(model)
        if not path.is_file() or file_sha256(path)!=sealed["model_sha256"]:
            raise ValueError("Completed candidate artifact differs")
        integrity=read_json(path.parent/"artifact_integrity.json")["files"]
        if not {"model.joblib","metadata.json"}<=set(integrity) or any(
            Path(name).name!=name or file_sha256(path.parent/name)!=digest for name,digest in integrity.items()):
            raise ValueError("Completed candidate integrity differs")
    ranking=pd.read_csv(context.tables/"competition_ranking.csv")
    return CompetitionOutcome(context.root,ranking,summary.get("winner"),ranking.algorithm.tolist(),[])


def run_final_evaluation(device,config=None):
    cfg=load_config("model_2")
    config=config or load_config("model_2_fine_tuning")
    policy=validate_final_policy(config)
    source=PROJECT_ROOT/cfg["training"]["manifest_path"]
    prepared=require_ready(source,cfg)
    closure=verify_closure(prepared)
    inputs=seal_inputs(config["reference"]["run_id"],policy["refined_run"],prepared,cfg,closure)
    context=RunContext.create("model_2",training_signature=_signature(prepared,inputs,policy),resume=True)
    if context.resumed and context.tracker.state==RunState.COMPLETED:
        print("↻ Evaluación final completa: se reutiliza la evidencia, sin nuevos ajustes.",flush=True)
        return _completed(context)
    context.tracker.set_state(RunState.RUNNING,run_kind="final_evaluation",reference_run=inputs["original"]["run_id"],
        refined_run=inputs["refined"]["run_id"],release_gate_pass=False)
    from lithiumscope.runtime.graceful_shutdown import get_shutdown_manager
    get_shutdown_manager().register_cleanup(context.tracker.cancel_if_active)
    with refinement_state_guard(context):
        return _evaluate(context,cfg,device,prepared,closure,inputs,policy)


def _evaluate(context,cfg,device,prepared,closure,inputs,policy):
    source=prepared/"prepared_manifest.csv"
    manifest=pd.read_csv(source)
    seed=int(cfg["model"]["random_seed"])
    set_global_seed(seed)
    q=float(cfg["model"]["high_lithium_quantile"])
    fixed=cfg["model"].get("fixed_threshold_ppm")
    inner_folds=int(cfg["validation"]["inner_folds"])
    li=cfg["training"]["lithium_column"];group=cfg["training"].get("spatial_group_column","spatial_group")
    print("\n"+"="*76+"\nLITHIUMSCOPE | EVALUACIÓN FINAL M2: ESPECTRAL / GEOGRÁFICA\n"+"="*76)
    print(f"Evaluación: {context.run_id}\n  Entrenamiento: {inputs['original']['run_id']}\n  Fine-tuning: {inputs['refined']['run_id']}")
    print("  Cero ajustes exteriores nuevos. Ponderación y calibración seleccionadas en TRAIN.")
    data=prepare_scientific_data(cfg,context,fixed,li,source,q,int(cfg["validation"]["folds"]),seed,group,prepared=prepared)
    original,refined=verify_inputs(inputs,manifest,data)
    write_json(context.manifests/"final_evaluation_inputs.json",{"references":inputs,"closure":closure,"policy":policy})
    options=CompetitionOptions(fixed,inner_folds,li,source,cfg["optimization"],q,seed)
    manifests=prepare_scientific_manifests(context,data,options)
    ranking=evaluate_archived(context,original,refined,manifest,data,policy,inputs["refinement_policy"],inner_folds)
    status=finalize_reports(source,context.tables,context.tables,strict=True)
    triples=status["reports"]["three_zone"]["result"]["summary"]["arms"]
    ranking["three_zone_top1_accuracy"]=ranking.algorithm.map({k:v["top1_accuracy"] for k,v in triples.items()})
    report=paired_reports(context,ranking,policy,inputs["refinement_policy"]["bootstrap_repetitions"])
    winner=report["candidate"]
    ranking["recommended_for_review"]=ranking.algorithm.eq(winner)
    write_table(context.tables/"competition_ranking.csv",ranking)
    print("\n"+ranking[["label","roc_auc_mean","average_precision_mean","brier_score_mean","operating_balanced_accuracy_mean","operating_recall_mean","three_zone_top1_accuracy"]].round(4).to_string(index=False))
    path=None;details={}
    if winner:
        print(f"\nCandidato para revisión: {winner} (no equivale a superioridad confirmada).",flush=True)
        path,details=persist_selected(context,refined,winner,cfg,data,manifest,device,inputs,policy,report,manifests)
    else:
        print("\nNo se justifica un nuevo ajuste definitivo: conservar referencias y revisar datos/representación.",flush=True)
    workbooks = export_thematic(context.exports, context.tables.glob("*.csv"), scope="training")
    artifacts=[*context.tables.glob("*.csv"),*context.manifests.glob("*.json"),*workbooks]
    artifacts=[p for p in artifacts if p.name!="final_evaluation_completion.json"]
    write_json(context.manifests/"final_evaluation_completion.json",
        {"files":{p.relative_to(context.root).as_posix():file_sha256(p) for p in artifacts},
         "model_sha256":file_sha256(path) if path else None})
    context.tracker.set_state(RunState.COMPLETED,winner=winner,model_path=str(path) if path else None,
        final_decision=report["decision"],final_candidate_details=details,release_gate_pass=False,
        release_gate_reason="no_independent_external_holdout",failed_algorithms=[],outer_model_fits=0)
    build_dashboard(context.root,"LithiumScope — M2 · Evaluación final espectral-geográfica")
    return CompetitionOutcome(context.root,ranking,winner,ranking.algorithm.tolist(),[])
