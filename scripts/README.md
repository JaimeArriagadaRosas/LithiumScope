# Scripts de LithiumScope

Los 54 archivos Python existentes se conservan. Se clasifican por responsabilidad, sin retirar procedimientos históricos ni introducir alias de compatibilidad. Ejecutar desde la raíz del checkout en el entorno del proyecto. Para módulos que importan otros scripts, usar `python -m scripts.<ruta_del_módulo>` (sin `.py`). No ejecutar herramientas de recuperación, reinicio o entrenamiento experimental sin autorización explícita y revisión de sus entradas.

## Validación

```bash
python scripts/validation/check_internal_imports.py
python scripts/validation/check_code_size.py --check
python scripts/validation/check_portability.py --report .cache/portability/report.json
python scripts/validation/run_tests.py --coverage -- -q
```

## Inventario por responsabilidad

### validation/

Validación estática, preflight, ejecución de pytest y clasificación.

- [`check_code_size.py`](validation/check_code_size.py)
- [`check_internal_imports.py`](validation/check_internal_imports.py)
- [`check_portability.py`](validation/check_portability.py)
- [`pytest_classification.py`](validation/pytest_classification.py)
- [`pytest_console.py`](validation/pytest_console.py)
- [`pytest_progress.py`](validation/pytest_progress.py)
- [`run_tests.py`](validation/run_tests.py)
- [`software_checks.py`](validation/software_checks.py)

### validation/test_reporting/

Utilidades de evidencia, resultados, arquitectura y logs de pruebas.

- [`__init__.py`](validation/test_reporting/__init__.py)
- [`aggregation.py`](validation/test_reporting/aggregation.py)
- [`architecture.py`](validation/test_reporting/architecture.py)
- [`evidence.py`](validation/test_reporting/evidence.py)
- [`log_layout.py`](validation/test_reporting/log_layout.py)
- [`outcomes.py`](validation/test_reporting/outcomes.py)

### benchmarks/

Mediciones controladas de aceleración, recursos y pipeline.

- [`benchmark_acceleration.py`](benchmarks/benchmark_acceleration.py)
- [`benchmark_pipeline_resources.py`](benchmarks/benchmark_pipeline_resources.py)
- [`benchmark_resource_policy.py`](benchmarks/benchmark_resource_policy.py)

### scientific/model_1/

Auditorías y diagnósticos de datos, entrenamiento y releases M1.

- [`audit_m1_extreme_provenance.py`](scientific/model_1/audit_m1_extreme_provenance.py)
- [`audit_m1_high_lithium.py`](scientific/model_1/audit_m1_high_lithium.py)
- [`audit_m1_historical_extremes.py`](scientific/model_1/audit_m1_historical_extremes.py)
- [`audit_m1_preprocessing_contract.py`](scientific/model_1/audit_m1_preprocessing_contract.py)
- [`audit_m1_source_reconciliation.py`](scientific/model_1/audit_m1_source_reconciliation.py)
- [`audit_m1_spatial_training_contract.py`](scientific/model_1/audit_m1_spatial_training_contract.py)
- [`audit_m1_statistical_baselines.py`](scientific/model_1/audit_m1_statistical_baselines.py)
- [`external_lithium_evidence_audit.py`](scientific/model_1/external_lithium_evidence_audit.py)
- [`m1_dual_release_diagnostics.py`](scientific/model_1/m1_dual_release_diagnostics.py)

### scientific/model_2/

Preflight de expansión espectral M2.

- [`m2_spectral_expansion_preflight.py`](scientific/model_2/m2_spectral_expansion_preflight.py)

### scientific/model_2/audits/

Auditorías históricas y de paridad M2.

- [`audit_historical_m2_checkpoints.py`](scientific/model_2/audits/audit_historical_m2_checkpoints.py)
- [`audit_historical_m2_competitions.py`](scientific/model_2/audits/audit_historical_m2_competitions.py)
- [`audit_m2_physical_v5.py`](scientific/model_2/audits/audit_m2_physical_v5.py)
- [`audit_m2_v4_inference_parity.py`](scientific/model_2/audits/audit_m2_v4_inference_parity.py)

### scientific/model_2/rededge_v4/

Experimentos, datos, competición, reportes e inferencia Red Edge V4.

- [`m2_rededge_v4_build.py`](scientific/model_2/rededge_v4/m2_rededge_v4_build.py)
- [`m2_rededge_v4_competition.py`](scientific/model_2/rededge_v4/m2_rededge_v4_competition.py)
- [`m2_rededge_v4_nested.py`](scientific/model_2/rededge_v4/m2_rededge_v4_nested.py)
- [`m2_rededge_v4_report.py`](scientific/model_2/rededge_v4/m2_rededge_v4_report.py)
- [`m2_v4_bundle_candidate.py`](scientific/model_2/rededge_v4/m2_v4_bundle_candidate.py)
- [`m2_v4_document_result.py`](scientific/model_2/rededge_v4/m2_v4_document_result.py)
- [`m2_v4_inference.py`](scientific/model_2/rededge_v4/m2_v4_inference.py)
- [`m2_v4_nested_overfit_audit.py`](scientific/model_2/rededge_v4/m2_v4_nested_overfit_audit.py)
- [`m2_v4_new_site_effect.py`](scientific/model_2/rededge_v4/m2_v4_new_site_effect.py)
- [`m2_v4_new_sites.py`](scientific/model_2/rededge_v4/m2_v4_new_sites.py)
- [`m2_v4_paired_77_ablation.py`](scientific/model_2/rededge_v4/m2_v4_paired_77_ablation.py)
- [`m2_v4_scientific_diagnostics.py`](scientific/model_2/rededge_v4/m2_v4_scientific_diagnostics.py)
- [`m2_v4_spectral_identity_audit.py`](scientific/model_2/rededge_v4/m2_v4_spectral_identity_audit.py)

### scientific/shared/

Curvas, Optuna y paridad de inferencia transversales.

- [`audit_historical_optuna.py`](scientific/shared/audit_historical_optuna.py)
- [`preflight_learning_curves.py`](scientific/shared/preflight_learning_curves.py)
- [`verify_historical_inference.py`](scientific/shared/verify_historical_inference.py)

### scientific/integrated/

Comparación e integración M1/M2.

- [`m1_new_m2_old_integration.py`](scientific/integrated/m1_new_m2_old_integration.py)

### maintenance/recovery/

Restauración, importación y preservación de evidencia histórica.

- [`import_historical_data.py`](maintenance/recovery/import_historical_data.py)
- [`import_rededge_evidence.py`](maintenance/recovery/import_rededge_evidence.py)
- [`package_recovered_history.py`](maintenance/recovery/package_recovered_history.py)
- [`restore_scientific_evidence.py`](maintenance/recovery/restore_scientific_evidence.py)
- [`sanitize_historical_evidence.py`](maintenance/recovery/sanitize_historical_evidence.py)

### maintenance/model_2/

Reinicio explícito de artefactos experimentales M2.

- [`m2_v4_reset_training_artifacts.py`](maintenance/model_2/m2_v4_reset_training_artifacts.py)

## Trazabilidad

Consultar el [catálogo de reubicaciones](../src/lithiumscope/tools/inspection/catalogs/scientific-script-relocation.json) y las [rutas científicas anteriores](scientific/README.md). Los nombres históricos son evidencia de migración, no comandos operativos. La reorganización no modifica datos congelados, modelos, configuraciones ni resultados históricos. Su validación local está pendiente.

## Migración temporal aprobada — fase 6 M1

- [migrate_fine_tuning_phase6.py](maintenance/recovery/migrate_fine_tuning_phase6.py): traslado de siete directorios y verificación de 360 archivos, dry-run por defecto; apply con layout v2 instalado y escritores detenidos. Retirar solo tras verificar recibo y consumidores. No ejecuta fits ni modifica evidencia sellada.
