"""Run the existing M2 treatment laboratory against its prepared data, without saving models."""
from importlib.metadata import version,PackageNotFoundError
from pathlib import Path

import pandas as pd
import numpy as np

from lithiumscope.core.config import load_config
from lithiumscope.core.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.resources.detection.device import detect_device
from lithiumscope.results.atomic_exports import write_json,write_table
from lithiumscope.results.organization.layout import experiment_result_root
from lithiumscope.model_2.preparation.targeted.evidence import read_json
from .data import PreparedCohort
from .fit import Arm,BUDGET,base_arms,evaluate
from .selection import run_inner
from .learning import learning_curves


def _signature(cohort,cfg,algorithms,device):
    from lithiumscope.model_2.training import factory
    from lithiumscope.experiments.generalization import arms
    code=[*Path(__file__).parent.glob("*.py"),Path(factory.__file__),Path(arms.__file__),
          *(Path(factory.__file__).parent/"algorithms").glob("*.py")]
    packages={}
    for name in ("numpy","pandas","scikit-learn","xgboost","catboost"):
        try:
            packages[name]=version(name)
        except PackageNotFoundError:
            packages[name]="missing"
    return canonical_json_hash({"preparation":file_sha256(cohort.directory/"manifest.json"),
        "algorithms":algorithms,"seed":cfg["model"]["random_seed"],"budget":BUDGET,
        "code":{str(p.parent.name)+"/"+p.name:file_sha256(p) for p in code},
        "packages":packages,"device":device.accelerator,"xgboost_cuda":getattr(device,"xgboost_cuda_available",False),
        "catboost_gpu":getattr(device,"catboost_gpu_available",False)})


def _checkpoint(path,key):
    try:
        data=read_json(path)
        if data["key"]==key and data["digest"]==canonical_json_hash(data["result"]) and data["result"]["state"]=="complete":
            return data["result"]
    except (OSError,ValueError,KeyError,TypeError):
        pass
    return None


def _run_partition(cohort,parts,algorithm,device,seed,cfg):
    fold=parts[0].fold
    def progress(arm,part,row):
        detail=f"AUC={row['roc_auc']:.4f} | AP={row['ap']:.4f} | gap={row['auc_gap']:+.4f}" if row["state"]=="ok" else row.get("reason","bloqueado")
        print(f"  {algorithm} | fold {fold} | interno {part.inner} | {arm.name} | {detail}",flush=True)
    inner,ranking=run_inner(cohort,parts,algorithm,device,seed,evaluate,progress)
    ranks=[{**a.record(),"roc_auc_mean":auc,"ap_mean":ap,"auc_gap_mean":gap,"rank":i}
           for i,(a,auc,ap,gap) in enumerate(ranking,1)]
    outer,predictions,curves=[],[],[]
    winner=ranking[0][0] if ranking else None
    if fold:
        cached={}
        for mode,arm in (("reference",Arm()),("selected_inner",winner)):
            row={"mode":mode,**(arm.record() if arm else {"arm":None})}
            try:
                if arm is None:
                    raise ValueError("No complete inner treatment")
                if arm not in cached:
                    cached[arm]=evaluate(cohort,parts[0],algorithm,arm,device,seed)
                values,scores,truth=cached[arm]
                row.update(values,state="ok",reused_same_fit=mode=="selected_inner" and arm==Arm())
                predictions.extend({"mode":mode,"position":int(j),"sample_id":str(cohort.manifest.sample_id.iloc[j]),
                    "actual":int(y),"score":float(s),"score_kind":values["score_kind"],
                    "historical":bool(j<cohort.historical_count)} for j,y,s in zip(parts[0].reserved,truth,scores,strict=True))
            except Exception as exc:
                row.update(state="failed",reason=str(exc))
            outer.append(row)
        print(f"  [EXTERIOR] {algorithm} | fold {fold} | seleccionado: {winner.name if winner else 'N/D'}",flush=True)
    elif winner is not None:
        curves=learning_curves(cohort,parts,algorithm,winner,device,seed,cfg)
        curves.extend({**r,"algorithm":algorithm,"group_fraction":1.,"scope":"exploratory_fixed_inner_endpoint"}
                      for r in inner if r["state"]=="ok" and r["arm"]==winner.name)
    state="complete" if (winner is not None and any(a==Arm() for a,*_ in ranking)
                          and not any(r["state"]=="failed" for r in inner+outer)
                          and (fold==0 or len(outer)==2)) else "partial"
    return {"state":state,"inner":inner,"ranking":ranks,"outer":outer,"predictions":predictions,"curves":curves,
            "unique_outer_fits":sum(r["state"]=="ok" and not r.get("reused_same_fit",False) for r in outer)}


def _export(destination,completed,algorithms,outer_count):
    tables={name:[] for name in ("inner","ranking","outer","predictions","curves")}
    for (algorithm,fold),result in completed.items():
        for name,rows in tables.items():
            rows.extend({**r,"algorithm":algorithm,"outer_fold":fold} for r in result[name])
    for name,rows in tables.items():
        write_table(destination/f"{name}.csv",pd.DataFrame(rows))
    outer=pd.DataFrame(tables["outer"])
    good=outer.loc[outer.state.eq("ok")] if not outer.empty else outer
    summary=[]
    for algorithm in algorithms:
        for mode in ("reference","selected_inner"):
            sub=good.loc[good.algorithm.eq(algorithm)&good["mode"].eq(mode)] if not good.empty else good
            if len(sub)!=outer_count:
                continue
            row={"algorithm":algorithm,"mode":mode,"folds":len(sub)}
            for name in ("roc_auc","ap","train_roc_auc","train_ap","auc_gap","historical_roc_auc","historical_ap",
                         "provisional_roc_auc","provisional_ap","fit_rows","features"):
                values=pd.to_numeric(sub[name],errors="coerce").dropna()
                row[name+"_mean"]=float(values.mean()) if len(values) else None
                row[name+"_std"]=float(values.std(ddof=0)) if len(values) else None
            summary.append(row)
    write_table(destination/"summary.csv",pd.DataFrame(summary))
    paired=[]
    if not good.empty:
        for (algorithm,fold),sub in good.groupby(["algorithm","outer_fold"]):
            if set(sub["mode"])!={"reference","selected_inner"}:
                continue
            ref=sub.loc[sub["mode"].eq("reference")].iloc[0]
            alt=sub.loc[sub["mode"].eq("selected_inner")].iloc[0]
            paired.append({"algorithm":algorithm,"fold":int(fold),"arm":alt.arm,
                "delta_auc":alt.roc_auc-ref.roc_auc,"delta_ap":alt.ap-ref.ap,
                "delta_gap":alt.auc_gap-ref.auc_gap})
    write_table(destination/"paired_deltas.csv",pd.DataFrame(paired))
    shortlist=[{**r,"algorithm":a,"scope":"full_development_inner_only"}
               for (a,f),result in completed.items() if f==0 for r in result["ranking"][:3]]
    write_table(destination/"training_shortlist.csv",pd.DataFrame(shortlist))
    return summary,shortlist


def run_targeted_screen(source,*,all_families=False,output_root=None,device=None):
    cfg=load_config("model_2")
    cohort=PreparedCohort(source,cfg)
    algorithms=list(cfg["model"]["algorithms"]) if all_families else ["random_forest"]
    device=device or detect_device(prefer_gpu=False)
    signature=_signature(cohort,cfg,algorithms,device)
    root=Path(output_root)/"model_2" if output_root is not None else experiment_result_root(RESULTS_DIR,"model_2")/"targeted"
    destination=root/("screen_"+signature[:20])
    destination.mkdir(parents=True,exist_ok=True)
    checkpoints=destination/"checkpoints"
    checkpoints.mkdir(exist_ok=True)
    completed={}
    outer_count=len(cohort.partitions)-1
    inner_count=len(cohort.partitions[0])-1
    maximum=len(algorithms)*((outer_count+1)*(len(base_arms())+5)*inner_count+outer_count*2+inner_count*2)
    print(f"\nM2 | EVALUACIÓN INTEGRAL DE TRATAMIENTOS | {len(cohort.x)} filas | {int(cohort.eligible.sum())} QA")
    print(f"Preparación reutilizada: {cohort.directory.name} | familias={len(algorithms)} | ajustes diagnósticos máximo={maximum}",flush=True)
    print("Sin adquisición, sin Optuna, sin guardar ni activar modelos.",flush=True)
    for a,algorithm in enumerate(algorithms,1):
        for fold in [*range(1,outer_count+1),0]:
            path=checkpoints/f"{algorithm}_{fold}.json"
            key=canonical_json_hash({"signature":signature,"algorithm":algorithm,"fold":fold})
            result=_checkpoint(path,key)
            if result is None:
                print(f"\nFamilia {a}/{len(algorithms)} | {algorithm} | fold {fold if fold else 'selección final interna'}",flush=True)
                cohort.cache.clear()
                result=_run_partition(cohort,cohort.partitions[fold],algorithm,device,
                    int(cfg["model"]["random_seed"])+fold*100,cfg)
                write_json(path,{"key":key,"digest":canonical_json_hash(result),"result":result})
            else:
                print(f"[REUTILIZADO] {algorithm} | fold {fold}",flush=True)
            completed[algorithm,fold]=result
    summary,shortlist=_export(destination,completed,algorithms,outer_count)
    complete=all(r["state"]=="complete" for r in completed.values()) and len(summary)==2*len(algorithms)
    artifacts={p.relative_to(destination).as_posix():file_sha256(p) for p in destination.rglob("*")
               if p.is_file() and p!=destination/"manifest.json"}
    manifest={"state":"complete" if complete else "partial","scope":"development_only",
        "campaign":"m2_prepared_treatment_screen","signature":signature,
        "prepared_identity":cohort.directory.name,"prepared_manifest_sha256":file_sha256(cohort.directory/"manifest.json"),
        "source_sha256":cohort.record["source_sha256"],"rows":len(cohort.x),"eligible_rows":int(cohort.eligible.sum()),
        "algorithms":algorithms,"outer_folds":outer_count,"inner_folds":inner_count,
        "max_diagnostic_fits":maximum,"successful_inner_fits":sum(r["state"]=="ok" for c in completed.values() for r in c["inner"]),
        "successful_unique_outer_fits":sum(c["unique_outer_fits"] for c in completed.values()),
        "successful_learning_subset_fits":sum(r["state"]=="ok" and r["group_fraction"]<1 for c in completed.values() for r in c["curves"]),
        "fixed_budget":BUDGET,"summary":summary,"training_shortlist":shortlist,"artifacts":artifacts,
        "models_saved":False,"promotion":False,"independent_holdout":False,
        "selection":"inner_auc_then_ap_then_absolute_train_gap; outer is diagnostic only",
        "reference":"same prepared cohort and diagnostic classifier budget, not previous deployed release",
        "learning_curves":"exploratory final-inner groups, fixed endpoint; subset preprocessing refit locally",
        "compatibility":"170 input descriptors; saved transforms not modified; production integration pending"}
    write_json(destination/"manifest.json",manifest)
    print(f"\n[{manifest['state'].upper()}] Evaluación M2: {destination}",flush=True)
    if summary:
        print(pd.DataFrame(summary)[["algorithm","mode","roc_auc_mean","ap_mean","auc_gap_mean"]].to_string(index=False),flush=True)
    return destination
