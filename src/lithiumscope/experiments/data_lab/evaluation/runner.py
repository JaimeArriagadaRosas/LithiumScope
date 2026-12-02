"""Complete paired comparison of the current M1 treatments, no model release."""
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

import numpy as np
import pandas as pd

from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.logging.session import get_logger
from lithiumscope.resources.detection.device import detect_device
from lithiumscope.model_1.training.factory import build_pipeline
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema
from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator
from lithiumscope.results.atomic_exports import write_json,write_table
from ..preparation.variants import VARIANTS
from ..preparation.evidence import checked_file, BASE_SHA
from .checkpoint import load_checkpoint, MANIFEST_SHA
from .metrics import metrics,choose_inner,summarize,paired_fold_deltas
from .reuse import signature,reusable
from .publication import audit

ALGORITHMS=("hist_gradient_boosting","random_forest")
PARAMS={"hist_gradient_boosting":{"learning_rate":.06,"max_iter":350,"early_stopping":False,
            "max_leaf_nodes":31,"l2_regularization":.1,"loss":"squared_error"},
        "random_forest":{"n_estimators":350,"max_features":1.0,"min_samples_leaf":1,
            "min_samples_split":2,"max_depth":None,"bootstrap":True}}
logger=get_logger("experiments.data_lab.evaluation")


def fit_partition(algorithm,device,seed,data,matrix):
    x,y,groups,sources,_,_,_=data
    fit,held,train,reserved,state=matrix
    schema=FeatureSchema(state["numeric"],state["categorical"],2,"stable_v1")
    model=build_pipeline(algorithm,device,seed,schema,PARAMS[algorithm],target_transform="identity")
    fit_regression_estimator(model,train,y.iloc[fit],groups.iloc[fit])
    pred=np.asarray(model.predict(reserved),float).reshape(-1)
    train_pred=np.asarray(model.predict(train),float).reshape(-1)
    result=metrics(y.iloc[held],pred)
    result.update({"train_"+k:v for k,v in metrics(y.iloc[fit],train_pred).items()})
    records=pd.DataFrame({"row_id":x.index[held].astype(str),"group":groups.iloc[held].to_numpy(),
        "source":sources.iloc[held].to_numpy(),"actual":y.iloc[held].to_numpy(),"prediction":pred})
    return result,records


def _checkpoint_tables(directory,results,predictions,selections):
    write_table(directory/"fits.csv",pd.DataFrame(results))
    if predictions:
        write_table(directory/"predictions.csv",pd.concat(predictions,ignore_index=True))
    if selections:
        write_table(directory/"inner_selection.csv",pd.DataFrame(selections))


def run(source, *, root=None):
    root=Path(root) if root is not None else RESULTS_DIR
    source=Path(source)
    print("="*72+"\nEVALUACIÓN INTEGRAL DE TRATAMIENTOS | M1\n"+"="*72)
    print("[1/4] Verificar preparación, snapshot y contratos")
    preparation,manifest,data,plan,matrices=load_checkpoint(source,root=root)
    print(f"  Contratos verificados: {len(matrices)} | Cohorte: {len(data[0])}")
    print("  Reserva histórica: ensamblaje no certificado; ninguna nueva fila admitida.")
    output_root=root/"model_1/data_preparation/evaluation"
    total=len(ALGORITHMS)*len(matrices)
    identity=signature(source,ALGORITHMS,PARAMS)
    cached=reusable(output_root,identity,total)
    if cached is not None:
        print(f"[REUTILIZADO] Evaluación completa verificada: {cached}")
        print(pd.read_csv(cached/"summary.csv")[["algorithm","arm","rmse","r2","mae","tail_rmse","bias"]].round(4).to_string(index=False))
        return cached
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    directory=output_root/f"evaluation_{stamp}_{uuid4().hex[:8]}"
    directory.mkdir(parents=True,exist_ok=False)
    print("[2/4] Auditoría bibliográfica (solo diagnóstico)")
    bibliography=audit(source,preparation,data,plan)
    write_table(directory/"publication_overlap.csv",bibliography)
    pub_summary=bibliography.groupby(["outer_fold","inner_fold"]).agg(
        rows=("row_id","size"),reference_available=("reference_available","sum"),
        recovered=("reference_recovered","sum"),known_overlap=("known_overlap_with_train","sum")).reset_index()
    write_table(directory/"publication_overlap_summary.csv",pub_summary)
    device=detect_device(prefer_gpu=False)
    results,predictions,selections=[],[],[]
    selected_outer=[]
    print(f"[3/4] Comparación pareada | {len(ALGORITHMS)} familias | {len(VARIANTS)} variantes | {total} ajustes previstos")
    attempted=0
    for algorithm in ALGORITHMS:
        print(f"\n  {algorithm}",flush=True)
        for fold,(_,_,inner) in enumerate(plan,1):
            inner_frames=[]
            # Selection is computed before the first outer prediction.
            for i in [*range(1,len(inner)+1),0]:
                if i==0:
                    chosen=None
                    try:
                        chosen,records=choose_inner(pd.concat(inner_frames,ignore_index=True),len(inner))
                        selections.extend({"algorithm":algorithm,"outer_fold":fold,**r} for r in records)
                    except (ValueError,TypeError,KeyError) as exc:
                        selections.append({"algorithm":algorithm,"outer_fold":fold,
                                           "selected":False,"reason":str(exc)})
                for arm in VARIANTS:
                    context={"algorithm":algorithm,"outer_fold":fold,"inner_fold":i,"arm":arm}
                    attempted+=1
                    try:
                        result,rows=fit_partition(algorithm,device,42+10*fold+i,data,matrices[(fold,i,arm)])
                        rows=rows.assign(**context)
                        results.append({**context,"state":"ok",**result})
                        predictions.append(rows)
                        if i:
                            inner_frames.append(rows)
                        elif arm==chosen:
                            selected_outer.append(rows.assign(arm="selected_inner",selected_arm=arm))
                    except Exception as exc:
                        logger.exception("Treatment fit blocked: %s",context)
                        results.append({**context,"state":"failed","reason":str(exc)})
                if i==0:
                    print(f"    Fold {fold}/{len(plan)} | selección interior: {chosen or 'BLOQUEADA'} | {attempted}/{total} ajustes",flush=True)
            _checkpoint_tables(directory,results,predictions,selections)
    print("\n[4/4] Métricas, guardas y evidencias")
    fits=pd.DataFrame(results)
    all_predictions=pd.concat(predictions,ignore_index=True) if predictions else pd.DataFrame()
    outer=all_predictions.loc[all_predictions.inner_fold.eq(0)] if len(all_predictions) else pd.DataFrame()
    if selected_outer:
        outer=pd.concat([outer,*selected_outer],ignore_index=True)
    summary,segments=summarize(outer)
    expected=len(data[0])
    complete=(len(fits)==total and fits.state.eq("ok").all() and len(summary)==len(ALGORITHMS)*(len(VARIANTS)+1)
              and summary.rows.eq(expected).all() and summary.folds.eq(len(plan)).all())
    if len(summary):
        controls=summary.loc[summary.arm.eq("reference"),["algorithm","rmse","mae","tail_rmse","tail_bias"]]
        summary=summary.merge(controls,on="algorithm",suffixes=("","_reference"),how="left")
        summary["delta_rmse"]=summary.rmse-summary.rmse_reference
        summary["delta_mae"]=summary.mae-summary.mae_reference
        summary["delta_tail_rmse"]=summary.tail_rmse-summary.tail_rmse_reference
        summary["outer_descriptive_guards"]=(summary.delta_rmse.lt(0)&summary.delta_mae.le(0)
            &summary.delta_tail_rmse.le(0)&summary.tail_bias.abs().le(summary.tail_bias_reference.abs())
            &summary.negative_predictions.eq(0)&summary.rows.eq(expected))
    write_table(directory/"summary.csv",summary)
    write_table(directory/"segments.csv",segments)
    write_table(directory/"paired_fold_deltas.csv",paired_fold_deltas(segments))
    write_table(directory/"outer_predictions.csv",outer)
    checked_file(source,BASE_SHA)
    checked_file(preparation/"manifest.json",MANIFEST_SHA)
    if signature(source,ALGORITHMS,PARAMS)!=identity:
        raise ValueError("Scientific evaluation identity changed during execution")
    output={"state":"complete" if complete else "partial","scope":"M1_paired_development_only",
        "signature":identity,
        "preparation_run":preparation.name,"preparation_manifest_sha256":MANIFEST_SHA,
        "prepared_identity":manifest["prepared_identity"],"source_sha256":BASE_SHA,
        "development_protocol":manifest["development_protocol"],
        "algorithms":list(ALGORITHMS),"parameters":PARAMS,"arms":list(VARIANTS),
        "expected_fits":total,"attempted_fits":attempted,"successful_fits":int(fits.state.eq("ok").sum()),
        "failed_fits":int(fits.state.ne("ok").sum()),"new_rows_approved":0,
        "historical_lineage_certified":False,"independent_holdout":False,
        "selection":"inner pooled RMSE, MAE and tail guards; outer results descriptive only",
        "promotion":False,"production_changed":False,
        "artifacts":{p.name:file_sha256(p) for p in directory.iterdir() if p.is_file()}}
    write_json(directory/"manifest.json",output)
    for name,digest in output["artifacts"].items():
        checked_file(directory/name,digest)
    print(f"  Ajustes correctos: {output['successful_fits']}/{total}")
    if len(summary):
        print(summary[["algorithm","arm","rmse","r2","mae","tail_rmse","bias"]].round(4).to_string(index=False))
    print(f"  Estado: {output['state']} | Evidencias: {directory}")
    print("  Sin selección por TEST, sin promoción ni cambios de producción.")
    return directory
