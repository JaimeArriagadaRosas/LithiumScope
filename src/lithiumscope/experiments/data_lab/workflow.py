"""Separate descriptive EDA and deterministic preparation / TRAIN-only preflight."""
from __future__ import annotations

import json
from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.logging.session import get_logger
from .source_studies.registry import run_candidate_eda, studies_for


def key_for(group,source):
    if group not in {"model_1","model_2"}:
        raise ValueError("Unknown model group")
    cfg=load_config(group)
    if group=="model_1":
        from lithiumscope.model_1.preparation.research_guard import require_training_source
        require_training_source(source)
        from lithiumscope.core.execution.resume import build_training_signature
        upstream=build_training_signature(group,source,("app",group))
    else:
        from lithiumscope.model_2.preparation.features.v4_inputs import build_scientific_training_signature
        upstream=build_scientific_training_signature(source,cfg)
    from lithiumscope.core.reproducibility.eda_identity import cache_key
    return cache_key(group, source, cfg, upstream)


def analyze(group, source, *, include_candidates=True, source_error=None, source_blocked=False, display_canonical=None):
    if group=="model_1":
        from lithiumscope.model_1.eda.pipeline import run_eda
    elif group=="model_2":
        from lithiumscope.model_2.eda.pipeline import run_eda
    else:
        raise ValueError("Unknown model group")
    from lithiumscope.results import eda_cache
    evidence = None
    canonical_state = "complete"
    manifest = {}
    if include_candidates:
        print("\n" + "="*72 + f"\nANÁLISIS EXPLORATORIO | MODELO {group[-1]}\n" + "="*72, flush=True)
        print("\n[1] Dataset canónico | preparación y perfiles por fuente", flush=True)
    try:
        if source is None:
            raise (ValueError if source_blocked else FileNotFoundError)(source_error or "Canonical source unavailable")
        key=key_for(group,source)
        evidence=eda_cache.lookup(group,source,key)
        if evidence is None:
            evidence=run_eda(source)
            eda_cache.record(group,source,evidence,key,key_for(group,source))
        else:
            print(f"[OK] EDA descriptivo reutilizado: {evidence.name}")
        manifest = json.loads((evidence/"manifest.json").read_text(encoding="utf-8"))
    except Exception as exc:
        if not include_candidates:
            raise
        canonical_state = "missing" if isinstance(exc, FileNotFoundError) else "blocked"
        source_error = f"{type(exc).__name__}: {exc}"
        evidence = None
        print(f"[{canonical_state.upper()}] Dataset canónico: {source_error}", flush=True)
        get_logger("experiments.data_lab").exception("Canonical EDA unavailable: %s", group)
    displayed = display_canonical(evidence) if display_canonical and evidence is not None else None
    records, retired, inventory = run_candidate_eda(group,source,canonical_state=canonical_state,
        detailed=True) if include_candidates else ([], [], None)
    get_logger("experiments.data_lab").info("Descriptive EDA model=%s run=%s candidate_records=%d",
        group,evidence.name if evidence is not None else None,len(records))
    state="complete" if canonical_state == "complete" and all(
        r["state"] in ("complete", "reused") for r in records) else "partial"
    return evidence,state,{"eda_path":str(evidence) if evidence is not None else None,
        "eda_manifest":manifest,"canonical_displayed":displayed,"canonical_state":canonical_state,"canonical_error":source_error,
        "candidate_sources":records,"retired_sources":retired,
        "source_inventory":str(inventory) if inventory is not None else None,
        "available_source_studies":[s.key for s in studies_for(group)],"model_fits":0,"treatment_plans_created":False}


def existing_eda(group, source):
    """Require exact, intact descriptive evidence from the independent EDA stage."""
    from lithiumscope.results.eda_cache import lookup
    path=lookup(group,source,key_for(group,source))
    if path is not None:
        return path
    raise FileNotFoundError("Ejecute primero el análisis exploratorio para esta fuente y configuración")


def prepare(group,source):
    if group == "model_1":
        from .preparation.runner import run
        return run(source)
    if group=="model_2" and load_config(group)["training"].get("targeted_preparation",{}).get("enabled"):
        from lithiumscope.model_2.preparation.targeted.runner import run
        return run(source)
    from lithiumscope.experiments.generalization.prepared import prepare_version
    from lithiumscope.experiments.generalization.preflight import prepare_treatments, require_treatments, show_treatments
    evidence=existing_eda(group,source)
    snapshot,_=prepare_version(group,source,run_eda=False)
    cfg=load_config(group)
    try:
        directory,manifest=require_treatments(snapshot,cfg)
        print(f"[OK] Tratamientos ya preparados y verificados: {directory}")
    except FileNotFoundError:
        directory,manifest=prepare_treatments(group,snapshot,cfg)
    show_treatments(directory,manifest)
    from lithiumscope.experiments.data_lab.preparation.evidence import collect
    record=collect(snapshot,evidence,directory,manifest)
    batch_report = record["batch_audit"]
    if batch_report is not None:
        print("\nAuditoría de lotes M1 (descriptiva, no se excluyen muestras):")
        for batch in batch_report["batches"][:5]:
            print(f"  Lote {batch['batch']} | {batch['prepared_rows']} filas | max Li={batch['maximum']} ppm")
    return manifest["state"],record
