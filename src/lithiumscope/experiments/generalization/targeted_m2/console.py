"""Compact, append-only diagnostic console. No model or selection decisions here."""
from collections import defaultdict
from time import monotonic

import numpy as np

from lithiumscope.core.hashing import file_sha256
from .fit import base_arms
from lithiumscope.experiments.generalization.progress import duration

# Exact presentation-only transition from 5bfda6a, in LF and Windows CRLF checkouts.
# Any subsequent change to runner.py outside these known bytes gets a new signature.
_RUNNER_COMPATIBILITY={
    "a35622600de6e701b8f8a42f7e3526be09e3150fde089cba90b74dc58681961c":"4639aa2dcf09ca91245507d800daaadc4d4aca07136d16c6a034da43536d89c9",
    "70811b068a1e37f662364dcc57e12efce1b8e63c2a6bc80699830be94b23e32e":"4f28b3dec2a54c922b97916861f1138eddabb19f426c1526cf14447ff2674f88",
}


def scientific_runner_hash(path):
    digest=file_sha256(path)
    return _RUNNER_COMPATIBILITY.get(digest,digest)


def number(value, signed=False):
    return "N/D" if value is None else format(float(value),"+.4f" if signed else ".4f")


class TreatmentConsole:
    def __init__(self,inner_count):
        self.inner_count=inner_count
        self.base={a.name for a in base_arms()}
        self.rows=defaultdict(list)
        self.counts=defaultdict(int)
        self.phase=None
        self.started=monotonic()

    def header(self,cohort,families,outer_count,maximum,device):
        print("\n"+"="*88)
        print("M2 | EVALUACIÓN INTEGRAL DE TRATAMIENTOS")
        print("="*88)
        print(f"Datos     : {len(cohort.x)} filas | {int(cohort.eligible.sum())} aptas QA")
        print(f"Preparación: {cohort.directory.name}")
        print(f"Validación : {outer_count} folds exteriores / {self.inner_count} internos")
        print(f"Alcance    : {families} familias | {families*(outer_count+1)} bloques | máximo {maximum} ajustes")
        print(f"Dispositivo: {device.accelerator.upper()} | {getattr(device,'name','')}")
        print("Modo       : diagnóstico; sin adquisición ni Optuna",flush=True)

    def family(self,index,total,algorithm):
        print("\n"+"="*88)
        print(f"FAMILIA {index}/{total} | {algorithm.upper()}")
        print("="*88,flush=True)

    def block(self,fold,total):
        label=f"FOLD EXTERIOR {fold}/{total}" if fold else "SELECCIÓN FINAL INTERNA"
        print(f"\n--- {label} ---",flush=True)

    def section(self,title):
        print(f"\n  {title}",flush=True)

    def _table(self,phase):
        self.phase=phase
        title="TRATAMIENTOS BASE" if phase=="base" else "COMBINACIONES SELECCIONADAS"
        self.section(title)
        print(f"  {'#':>3}  {'Tratamiento':<54} {'CV':>5} {'AUC':>7} {'AP':>7} {'Gap':>8} {'Tiempo':>8}",flush=True)
        print("  "+"-"*99,flush=True)

    def fit(self,arm,part,row):
        name=arm.name
        phase="base" if name in self.base else "combined"
        if phase!=self.phase:
            self._table(phase)
        self.rows[name].append(row)
        if len(self.rows[name])!=self.inner_count:
            return
        self.counts[phase]+=1
        rows=self.rows[name]
        good=[r for r in rows if r["state"]=="ok"]
        elapsed=sum(r.get("elapsed_seconds",0) for r in good)
        values=[number(np.mean([r[k] for r in good]),k=="auc_gap") if good else "N/D"
                for k in ("roc_auc","ap","auc_gap")]
        index=self.counts[phase]
        print(f"  {index:3d}  {name:<54} {len(good):2d}/{self.inner_count:<2d} "
              f"{values[0]:>7} {values[1]:>7} {values[2]:>8} {duration(elapsed):>8}",flush=True)
        for r in rows:
            if r["state"]!="ok":
                print(f"       [ERROR] interno {r['inner_fold']}: {r.get('reason','N/D')}",flush=True)

    def inner_summary(self,inner,ranking):
        for r in inner:
            if r["state"]=="blocked_preflight":
                print(f"  [BLOQUEADO] {r['arm']} | preparación no disponible",flush=True)
        good=sum(r["state"]=="ok" for r in inner)
        failed=sum(r["state"]=="failed" for r in inner)
        blocked=sum(r["state"]=="blocked_preflight" for r in inner)
        print(f"\n  CV interna: {good} ajustes OK | {failed} errores | {blocked} tratamientos bloqueados")
        print("  Top 3 de validación interna:")
        for i,(arm,auc,ap,gap) in enumerate(ranking[:3],1):
            print(f"    {i}. {arm.name:<54} AUC {auc:.4f} | AP {ap:.4f} | gap {gap:+.4f}")
        if not ranking:
            print("    Sin tratamiento elegible.")
        print("  Gap = AUC TRAIN - AUC validación.",flush=True)

    def outer_result(self,row):
        label="Referencia" if row["mode"]=="reference" else "Selección"
        if row["state"]!="ok":
            print(f"    {label:<12} [ERROR] {row.get('reason','N/D')}",flush=True)
            return
        suffix=" (ajuste reutilizado)" if row.get("reused_same_fit") else ""
        print(f"    {label:<12} AUC {number(row['roc_auc'])} | AP {number(row['ap'])} | "
              f"TRAIN {number(row['train_roc_auc'])} | gap {number(row['auc_gap'],True)}{suffix}",flush=True)

    def outer_delta(self,outer):
        if len(outer)==2 and all(r["state"]=="ok" for r in outer):
            ref,alt=outer
            print(f"    Diferencia    AUC {alt['roc_auc']-ref['roc_auc']:+.4f} | "
                  f"AP {alt['ap']-ref['ap']:+.4f} | gap {alt['auc_gap']-ref['auc_gap']:+.4f}",flush=True)

    def curve_summary(self,curves):
        for fraction in (.5,.75,1.):
            rows=[r for r in curves if r["group_fraction"]==fraction]
            good=[r for r in rows if r["state"]=="ok"]
            auc=number(np.mean([r["roc_auc"] for r in good])) if good else "N/D"
            gap=number(np.mean([r["auc_gap"] for r in good]),True) if good else "N/D"
            print(f"    {fraction:4.0%} grupos | {len(good)}/{self.inner_count} OK | AUC {auc} | gap {gap}",flush=True)
            for row in rows:
                if row["state"]!="ok":
                    print(f"      [BLOQUEADO] interno {row['inner_fold']}: {row.get('reason','N/D')}",flush=True)

    def reused(self,fold,result):
        label=f"Fold exterior {fold}" if fold else "Selección final interna"
        ranking=result["ranking"]
        winner=ranking[0]["arm"] if ranking else "N/D"
        print(f"  [REUTILIZADO] {label} | {winner}",flush=True)

    def advance(self,completed,total):
        done=len(completed)
        successful=sum(r["state"]=="complete" for r in completed.values())
        partial=done-successful
        inner=sum(r["state"]=="ok" for c in completed.values() for r in c["inner"])
        errors=sum(r["state"]=="failed" for c in completed.values() for r in c["inner"]+c["outer"])
        print(f"\n  PROGRESO: {done}/{total} bloques ({done/total:.1%}) | {successful} completos | {partial} parciales")
        print(f"  CV interna acumulada: {inner} OK | errores internos/externos: {errors} | sesión {duration(monotonic()-self.started)}",flush=True)

    def final(self,manifest,destination):
        print("\n"+"="*88)
        print("RESUMEN FINAL | VALIDACIÓN EXTERIOR")
        print("="*88)
        print(f"  {'Familia':<25} {'AUC ref.':>8} {'AUC sel.':>8} {'Delta':>8} {'AP sel.':>8} {'Gap sel.':>9}")
        for algorithm in manifest["algorithms"]:
            rows={r["mode"]:r for r in manifest["summary"] if r["algorithm"]==algorithm}
            ref=rows.get("reference",{})
            alt=rows.get("selected_inner",{})
            a,b=ref.get("roc_auc_mean"),alt.get("roc_auc_mean")
            delta=number(b-a,True) if a is not None and b is not None else "N/D"
            print(f"  {algorithm:<25} {number(a):>8} {number(b):>8} {delta:>8} "
                  f"{number(alt.get('ap_mean')):>8} {number(alt.get('auc_gap_mean'),True):>9}")
        print("\n  Lista corta | selección final interna")
        for row in manifest["training_shortlist"]:
            if row["rank"]==1:
                print(f"    {row['algorithm']:<25} {row['arm']} | AUC {number(row['roc_auc_mean'])}")
        print(f"\n  Estado: {manifest['state'].upper()}")
        print(f"  Ajustes correctos: internos={manifest['successful_inner_fits']} | "
              f"exteriores={manifest['successful_unique_outer_fits']} | curvas={manifest['successful_learning_subset_fits']}")
        print(f"  Evidencias: {destination}",flush=True)
