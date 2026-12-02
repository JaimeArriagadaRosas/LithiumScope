"""Final closure: reuse the reviewed 240 fits, execute at most 100 new fits."""
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.logging.session import get_logger
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.resources.detection.device import detect_device
from lithiumscope.results.atomic_exports import write_json,write_table
from ..evaluation.checkpoint import load_checkpoint, MANIFEST_SHA
from ..evaluation.reuse import signature
from ..preparation.evidence import BASE_SHA,checked_file,read
from .archive import load_archive,HASHES
from .bibliography import consolidate,sensitivity_plan
from .experiments import jobs,execute,PARAMS,BUDGET
from .decisions import review,sensitivity_report

logger=get_logger("experiments.data_lab.closure")
OUTPUTS={"publication_catalog.csv","publication_membership.csv","publication_purge_plan.csv",
         "publication_purge_membership.csv","new_fits.csv","new_predictions.csv",
         "inner_selection.csv","outer_predictions.csv","summary.csv","segments.csv",
         "treatment_decisions.csv","publication_sensitivity.csv","data_closure.json"}


def identity(source):
    return canonical_json_hash({"evaluation_environment":signature(source,tuple(PARAMS),PARAMS),
        "archive_hashes":HASHES,"closure_code":{p.name:file_sha256(p) for p in sorted(Path(__file__).parent.glob("*.py"))}})


def reusable(root,key):
    for folder in sorted(root.glob("closure_*"),reverse=True):
        try:
            m=read(folder/"manifest.json")
            if (m.get("state")!="complete" or m.get("signature")!=key
                    or m.get("archived_fits_reused")!=240 or m.get("promotion") is not False
                    or m.get("new_fits_successful")!=m.get("new_fits_planned")
                    or not 90<=m.get("new_fits_planned",0)<=BUDGET
                    or set(m.get("artifacts",{}))!=OUTPUTS):
                continue
            for name,digest in m["artifacts"].items():
                checked_file(folder/name,digest)
            return folder
        except (OSError,ValueError,TypeError,KeyError):
            continue
    return None


def run(source, *, root=None):
    source=Path(source)
    root=Path(root) if root is not None else RESULTS_DIR
    print("="*72+"\nCIERRE CIENTÍFICO DE DATOS | M1\n"+"="*72)
    print("[1/4] Verificación de preparación y evaluación anterior")
    preparation,manifest,data,plan,matrices=load_checkpoint(source,root=root)
    archive,archived_manifest,old=load_archive(root,manifest,data,plan)
    key=identity(source)
    destination=root/"model_1/data_preparation/closure"
    cached=reusable(destination,key)
    if cached is not None:
        print(f"[REUTILIZADO] Cierre verificado: {cached}")
        return cached
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    folder=destination/f"closure_{stamp}_{uuid4().hex[:8]}"
    folder.mkdir(parents=True,exist_ok=False)
    print("  Contratos: 120 | Ajustes anteriores reutilizados: 240")
    print("[2/4] Consolidación bibliográfica y viabilidad de sensibilidad")
    refs,membership,catalog=consolidate(source,preparation,data)
    viable,purge_plan,purge_membership=sensitivity_plan(refs,data,plan)
    write_table(folder/"publication_catalog.csv",catalog)
    write_table(folder/"publication_membership.csv",membership)
    write_table(folder/"publication_purge_plan.csv",purge_plan)
    write_table(folder/"publication_purge_membership.csv",purge_membership)
    print(purge_plan[["outer_fold","original_train","retained_train","train_groups","train_tail_gt40","viable"]].to_string(index=False))
    pending=jobs(data,plan,matrices,viable)
    print(f"[3/4] Nuevas hipótesis | {len(pending)}/{BUDGET} ajustes previstos")
    device=detect_device(prefer_gpu=False)
    results,predictions=[],[]
    for n,job in enumerate(pending,1):
        regime,algorithm,arm,fold,i,_=job
        try:
            result,rows=execute(job,data,device)
            results.append(result)
            predictions.append(rows)
        except Exception as exc:
            logger.exception("Closure fit failed: %s %s %s %s %s",regime,algorithm,arm,fold,i)
            results.append({"regime":regime,"algorithm":algorithm,"arm":arm,
                            "outer_fold":fold,"inner_fold":i,"state":"failed","reason":str(exc)})
        print(f"  {n}/{len(pending)} | {regime} | {algorithm} | {arm} | {fold}.{i} | {results[-1]['state']}",flush=True)
        write_table(folder/"new_fits.csv",pd.DataFrame(results))
        if predictions:
            write_table(folder/"new_predictions.csv",pd.concat(predictions,ignore_index=True))
    fits=pd.DataFrame(results)
    complete=bool(len(fits)==len(pending) and fits.state.eq("ok").all())
    print("[4/4] Cierre de decisiones y evidencias")
    if complete:
        new=pd.concat(predictions,ignore_index=True)
        spatial=pd.concat([old,new.loc[new.regime.eq("spatial")]],ignore_index=True)
        selection,outer,summary,segments,decisions=review(spatial)
        sensitivity=sensitivity_report(new.loc[new.regime.eq("publication_purge")],old)
        write_table(folder/"inner_selection.csv",selection)
        write_table(folder/"outer_predictions.csv",outer)
        write_table(folder/"summary.csv",summary)
        write_table(folder/"segments.csv",segments)
        write_table(folder/"treatment_decisions.csv",decisions)
        write_table(folder/"publication_sensitivity.csv",sensitivity)
        print(decisions[["algorithm","arm","inner_guards_passed_folds","outer_rmse_wins","delta_rmse","recommendation"]].to_string(index=False))
        if len(sensitivity):
            print("\nSensibilidad bibliográfica (mismo TEST, TRAIN reducido):")
            print(sensitivity[["outer_fold","arm","purged_rmse","full_rmse","delta_rmse"]].round(4).to_string(index=False))
        else:
            print("  Sensibilidad: ningún fold viable; no se hicieron ajustes bibliográficos.")
    else:
        print("  [PARCIAL] No emitir decisiones con ajustes incompletos.")
    record={"state":"review_required" if complete else "blocked","canonical_rows":len(data[0]),
        "new_rows_approved":0,"production_changed":False,"historical_lineage_certified":False,
        "publication_identity_certified":False,"independent_holdout":False,
        "source_policy":{"mamani09":"retain","historical_georoc":"retain","andean":"restricted_recovery_closed",
            "felsic":"expansion_closed","chen":"retired","meixner":"retired","fernandez_turiel":"retired",
            "macusani":"quarantine"},
        "measurement_recovery":"closed_without_admission","missing_indicators":"not_recommended",
        "synthetic_augmentation":"historical_rejection_retained","spatial_protocol":"unchanged",
        "integration_authorized":False,"training_4b_authorized":False,
        "viable_publication_folds":sorted(viable),"blocked_publication_folds":[i for i in range(1,len(plan)+1) if i not in viable],
        "next":"Review evidence and approve family-specific contracts before production integration."}
    write_json(folder/"data_closure.json",record)
    checked_file(source,BASE_SHA)
    checked_file(preparation/"manifest.json",MANIFEST_SHA)
    load_archive(root,manifest,data,plan)
    if identity(source)!=key:
        raise ValueError("Scientific closure identity changed during execution")
    output={"state":"complete" if complete else "partial","scope":"M1_final_data_closure_development_only",
        "signature":key,"source_sha256":BASE_SHA,"preparation_manifest_sha256":MANIFEST_SHA,
        "archived_run":archive.name,"archived_signature":archived_manifest["signature"],
        "archived_fits_reused":240,"new_fits_budget":BUDGET,"new_fits_planned":len(pending),
        "new_fits_attempted":len(fits),"new_fits_successful":int(fits.state.eq("ok").sum()),
        "new_fits_failed":int(fits.state.ne("ok").sum()),"publication_folds_viable":len(viable),
        "parameters":PARAMS,"development_protocol":manifest["development_protocol"],
        "new_rows_approved":0,"promotion":False,"production_changed":False,
        "independent_holdout":False,"historical_lineage_certified":False,"integration_authorized":False,
        "artifacts":{p.name:file_sha256(p) for p in folder.iterdir() if p.is_file()}}
    if complete and set(output["artifacts"])!=OUTPUTS:
        raise ValueError("Closure evidence incomplete")
    write_json(folder/"manifest.json",output)
    for name,digest in output["artifacts"].items():
        checked_file(folder/name,digest)
    print(f"  Ajustes nuevos correctos: {output['new_fits_successful']}/{len(pending)}")
    print(f"  Estado: {output['state']} | Evidencias: {folder}")
    print("  Decisiones pendientes de revisión. Sin promoción ni entrenamiento productivo.")
    return folder
