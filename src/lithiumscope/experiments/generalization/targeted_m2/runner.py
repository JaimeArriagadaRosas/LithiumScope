"""Scientific closure of prepared M2 treatments: structural checks and bounded probes."""
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd

from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.results.atomic_exports import write_json,write_table
from .data import PreparedCohort
from .statistics import population_metrics,feature_metrics
from .decisions import summarize,probe_decisions
from .probe import MAX_FITS,run_probes


def run_targeted_screen(source,*,all_families=False,output_root=None,device=None):
    # Existing menu interface; all_families/device do not authorize competition.
    cfg=load_config("model_2")
    print("="*78+"\nEVALUACIÓN INTEGRAL DE TRATAMIENTOS | M2\n"+"="*78,flush=True)
    print("[1/4] Integridad de datos preparados",flush=True)
    cohort=PreparedCohort(source,cfg)
    print(f"  Datos: {len(cohort.x)} filas | {int(cohort.eligible.sum())} aptas | {len(cohort.readiness)} alternativas")
    print(f"  Preparación: {cohort.directory.name}",flush=True)
    root=Path(output_root)/"model_2" if output_root is not None else RESULTS_DIR/"model_2"/"data_preparation"/"closure"
    folder=root/("closure_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")+"_"+uuid4().hex[:8])
    folder.mkdir(parents=True)
    print("\n[2/4] Evaluación estadística de población y representación",flush=True)
    rows=[]
    for fold,parts in cohort.partitions.items():
        start=len(rows)
        for part in parts:
            subset=cohort.readiness.loc[(cohort.readiness.outer_fold==fold)&(cohort.readiness.inner_fold==part.inner)]
            for item in subset.itertuples():
                result={"outer_fold":fold,"inner_fold":part.inner,"kind":item.kind,"arm":item.arm}
                try:
                    if item.state!="complete":
                        raise ValueError("Prepared alternative unavailable")
                    data=cohort.alternative(part,item.kind,item.arm)
                    values=(population_metrics(cohort,part,item.arm,data,cfg["training"]["targeted_preparation"])
                        if item.kind=="population" else feature_metrics(cohort,part,item.arm,data))
                    result.update(state="ok",**values)
                except (ValueError,OSError,KeyError,IndexError) as exc:
                    result.update(state="failed",reason=str(exc))
                rows.append(result)
            cohort.cache.clear()
        batch=rows[start:]
        label="Ajuste final" if fold==0 else f"Fold exterior {fold}"
        print(f"  {label:<19} {sum(r['state']=='ok' for r in batch):3d}/{len(batch):3d} alternativas válidas",flush=True)
    metrics=pd.DataFrame(rows)
    write_table(folder/"treatment_statistics.csv",metrics)
    decisions=summarize(metrics)
    print("\n[3/4] Hipótesis de utilidad predictiva | prueba lineal acotada",flush=True)
    print(f"  Máximo: {MAX_FITS} ajustes pequeños | 3 folds internos | 4 hipótesis | sin Optuna",flush=True)
    probes=run_probes(cohort,metrics) if metrics.state.eq("ok").all() else pd.DataFrame(
        columns=["arm","inner_fold","state","fits_attempted"])
    write_table(folder/"diagnostic_probes.csv",probes)
    decisions=probe_decisions(decisions,probes)
    if not probes.empty:
        good=probes.loc[probes.state.eq("ok")]
        if len(good):
            print(good.groupby("arm")[["auc","ap","train_auc"]].mean().round(4).to_string(),flush=True)
    print("\n[4/4] Cierre y decisiones",flush=True)
    labels={"recommended":"RECOMENDADO","conditional":"CONDICIONAL","discarded":"DESCARTADO","insufficient_evidence":"EVIDENCIA INSUF."}
    print(f"  {'Tratamiento':<28} {'Decisión':<20} {'Contratos':>10}")
    print("  "+"-"*62)
    for row in decisions.itertuples():
        print(f"  {row.arm:<28} {labels[row.decision]:<20} {row.valid_partitions:>4}/{row.partitions:<4}")
    write_table(folder/"treatment_decisions.csv",decisions)
    failed=int(metrics.state.ne("ok").sum())
    attempted=int(probes.fits_attempted.sum())
    successful=int(probes.state.eq("ok").sum())
    state="complete" if failed==0 and successful==MAX_FITS else "partial"
    record={"state":state,"scope":"M2_data_closure_development_only","prepared_identity":cohort.directory.name,
        "prepared_manifest_sha256":file_sha256(cohort.directory/"manifest.json"),"rows":len(cohort.x),
        "eligible_rows":int(cohort.eligible.sum()),"checks":len(metrics),"failed_checks":failed,
        "diagnostic_fit_budget":MAX_FITS,"model_fits":attempted,"successful_diagnostic_fits":successful,
        "classifier":"fixed_logistic_regression","independent_holdout":False,"outer_test_used_for_selection":False,
        "archived_experiment_reused":False,"promotion":False,"models_saved":False,
        "decision_scope":"structural_utility_only; paired inner probes exploratory; review required",
        "integration_authorized":False,"artifacts":{p.name:file_sha256(p) for p in folder.glob("*.csv")}}
    write_json(folder/"manifest.json",record)
    print("\n"+"="*78)
    print(f"Estado: {state.upper()} | Contratos: {len(metrics)-failed}/{len(metrics)} | Pruebas lineales: {successful}/{attempted}")
    print(f"Evidencias: {folder}",flush=True)
    return folder
