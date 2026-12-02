# Scripts

## 1. Responsabilidad y alcance

El directorio `scripts/` contiene puntos de entrada ejecutables del checkout para validación, mediciones de rendimiento, estudios científicos específicos y mantenimiento de evidencia. No constituye un segundo paquete de implementación de LithiumScope.

Los procedimientos reutilizables pertenecen a los paquetes de `src/lithiumscope/`. Un script coordina una operación concreta, interpreta argumentos y conserva su evidencia según el contrato del componente propietario. Los nombres históricos de algunos scripts identifican estudios o poblaciones determinadas, no alternativas vigentes al pipeline principal.

La importación de un módulo no debe iniciar un entrenamiento, una descarga o una eliminación. Las operaciones con efectos materiales requieren invocación deliberada y las guardas específicas de su implementación.

## 2. Organización

```text
scripts/
├── benchmarks/
├── maintenance/
│   ├── model_2/
│   └── recovery/
├── scientific/
│   ├── integrated/
│   ├── model_1/
│   ├── model_2/
│   │   ├── audits/
│   │   └── rededge_v4/
│   └── shared/
└── validation/
    └── test_reporting/
```

| Área | Responsabilidad | Resultado habitual |
|---|---|---|
| benchmarks | Medición reproducible de recursos y ejecución. | Evidencia de rendimiento. |
| maintenance | Recuperación, traslado y mantenimiento controlado. | Planes, copias verificadas, recibos o archivos recuperados. |
| scientific | Investigaciones y auditorías científicas identificadas. | Diagnósticos y resultados experimentales. |
| validation | Validación técnica del checkout. | Logs, resultados de pytest y evidencia de verificaciones. |

Las rutas se resuelven con respecto a la raíz del checkout cuando así lo establece el script. La configuración científica, los manifests y los archivos de referencia no se reemplazan con valores copiados de documentación.

## 3. Validación técnica

### 3.1. Puntos de entrada

| Archivo | Contrato |
|---|---|
| run_tests.py | Runner de pruebas, aislamiento temporal, preflight opcional y evidencia persistente. |
| check_code_size.py | Medición y comprobación del límite físico de código; admite --check y --root. |
| check_internal_imports.py | Detección de referencias internas retiradas. |
| check_portability.py | Comprobación de portabilidad y reporte opcional mediante --report. |
| software_checks.py | Preflight y comparación acotada de artefactos protegidos. |
| pytest_classification.py | Clasificación de pruebas según catálogos y arquitectura. |
| pytest_console.py | Presentación y seguimiento de ejecución. |
| pytest_progress.py | Emisión de eventos durante la ejecución de pytest. |

El runner oficial admite `--preflight`, `--coverage`, `--json` y argumentos adicionales de pytest después de `--`. Los argumentos seleccionan el alcance; una ejecución focalizada no adquiere el significado de una suite integral.

```text
python scripts/validation/run_tests.py --preflight --coverage -- -q
python scripts/validation/run_tests.py -- tests/architecture -q
python scripts/validation/check_code_size.py --check
python scripts/validation/check_internal_imports.py
```

Los ejemplos muestran interfaces ejecutables, no son tareas pendientes de realizar.

### 3.2. Construcción de evidencia

| Módulo de validation/test_reporting | Función |
|---|---|
| aggregation.py | Agrupar resultados y alcances de pruebas. |
| architecture.py | Auditar organización de módulos de tests. |
| evidence.py | Conservar evidencia de colección, criterios e informes. |
| log_layout.py | Gestionar identidad de operación y registros de validación. |
| outcomes.py | Interpretar los resultados de ejecución y su clasificación. |

```mermaid
flowchart TD
    A[Argumentos del runner] --> B[Identidad y aislamiento]
    B --> C[Preflight opcional]
    C --> D[Pytest y eventos]
    D --> E[JUnit y cobertura]
    E --> F[Auditoría y agregación]
    F --> G[Estado y evidencias]
```

El runner elimina overrides de workspace y argumentos heredados que podrían alterar la selección. Los procesos utilizan el intérprete actual y el código del checkout. La verificación de artefactos protegidos se realiza sobre un inventario delimitado; no representa un escaneo exhaustivo de todos los datos científicos.

## 4. Benchmarks

| Script | Medición | Argumentos principales |
|---|---|---|
| benchmark_acceleration.py | Compatibilidad y comportamiento de aceleración. | --output, --execute |
| benchmark_pipeline_resources.py | Rendimiento y recursos de un pipeline medido. | --output, --execute, --rows |
| benchmark_resource_policy.py | Comportamiento de políticas de asignación. | --output |

Las mediciones deben mantener identificados el hardware, presupuesto, tamaño de trabajo y alcance. Un benchmark sintético no constituye una métrica científica de predicción. La opción --execute expresa la ejecución real del trabajo en los scripts que la admiten; no debe agregarse a una invocación de inspección por defecto.

La implementación de detección, planificación y monitorización pertenece a Resources. Los benchmarks no deben cambiar configuraciones canónicas, modelos activos ni criterios de selección para producir una cifra de rendimiento favorable.

## 5. Mantenimiento

### 5.1. Artefactos históricos

| Script | Operación y guardas |
|---|---|
| recovery/export_historical_workbooks.py | Exportación de vistas de evidencia; recibe --source y --output. |
| recovery/import_historical_data.py | Importación explícita de datos históricos desde source. |
| recovery/import_rededge_evidence.py | Recuperación de evidencia espectral desde source. |
| recovery/package_recovered_history.py | Empaquetado controlado con --map, --old-root, --organize, --finalize, --stage y autorización --apply según la fase. |
| recovery/restore_scientific_evidence.py | Restauración de archive; --apply permite la aplicación efectiva. |
| recovery/sanitize_historical_evidence.py | Saneamiento de evidencia recuperada según inventory, --old-root y --apply. |

El archivo `recovery/restore_map.json` define correspondencias de recuperación. `critical_sha256.txt` conserva hashes de elementos críticos. Estos datos son recursos de mantenimiento identificados, no parte de docs.

La recuperación distingue original, copia, derivado portable y archivo restaurado. La igualdad de nombre no demuestra equivalencia. Se comprueban hashes y relaciones antes de consolidar, trasladar o retirar evidencia. Las referencias históricas pueden requerir resolución explícita; no se deben actualizar indiscriminadamente manifests sellados.

### 5.2. Reset específico M2

`maintenance/model_2/m2_v4_reset_training_artifacts.py` pertenece al estudio histórico v4. La opción --execute tiene efectos sobre artefactos de entrenamiento de ese ámbito. No equivale a limpiar toda la raíz results ni es un requisito de ejecución de M2 actual. Su mera presencia no autoriza invocarlo.

El mantenimiento general pertenece a los propietarios de Results; los scripts específicos no sustituyen el inventario, las guardas de actividad ni los criterios de conservación.

## 6. Estudios científicos M1

Todos los scripts de esta sección se encuentran en `scientific/model_1/`.

| Script | Responsabilidad | Entrada explícita cuando existe |
|---|---|---|
| audit_m1_extreme_provenance.py | Revisar procedencia de valores extremos. | Contrato interno del estudio. |
| audit_m1_high_lithium.py | Auditar evidencia en concentraciones altas. | --archive, --output |
| audit_m1_historical_extremes.py | Comparar extremos históricos. | --source, --destination |
| audit_m1_preprocessing_contract.py | Verificar el contrato de preprocesamiento. | --dataset, --output |
| audit_m1_source_reconciliation.py | Auditar conciliación de fuentes. | Contrato interno del estudio. |
| audit_m1_spatial_training_contract.py | Examinar particiones y contrato espacial. | --dataset, --output |
| audit_m1_statistical_baselines.py | Revisar controles estadísticos. | Contrato interno del estudio. |
| external_lithium_evidence_audit.py | Examinar evidencia externa y exposición de entrenamiento. | --dataset-root, --training-manifest |
| m1_dual_release_diagnostics.py | Diagnóstico comparativo de referencias publicadas. | Contrato interno del estudio. |

Las auditorías conservan la diferencia entre población histórica, entrenamiento actual y evidencia externa. No constituyen una nueva competencia. La referencia de un estudio puede dejar de estar disponible localmente; en ese caso se debe registrar la limitación, no sustituirla por otra ejecución.

Los resultados no se incorporan al entrenamiento operativo sin una política de admisión explícita.

## 7. Estudios científicos M2

### 7.1. Auditorías y preflight

| Ruta relativa a scientific/model_2 | Responsabilidad | Argumentos principales |
|---|---|---|
| audits/audit_historical_m2_checkpoints.py | Revisar evidencia de checkpoints históricos. | Contrato interno. |
| audits/audit_historical_m2_competitions.py | Comparar referencias y candidatos de competencias históricas. | --historical-root, --output, --reference, --candidate |
| audits/audit_m2_physical_v5.py | Diagnóstico de representación física v5. | --output |
| audits/audit_m2_v4_inference_parity.py | Comparación de inferencia con referencia v4. | --model, --output, --trust-local-bundle |
| m2_spectral_expansion_preflight.py | Preflight de expansión espectral. | Contrato interno. |

La autorización para cargar un bundle confiable no implica que todo archivo serializado del workspace sea seguro. La paridad de inferencia comprueba comportamiento bajo entradas compatibles, no independencia de sitios ni desempeño exterior.

### 7.2. Campaña red-edge v4

Los siguientes scripts conservan entradas de investigación específicas bajo `scientific/model_2/rededge_v4/`.

| Script | Responsabilidad |
|---|---|
| m2_rededge_v4_build.py | Construcción de representación por cohorte; --cohort, --limit, --workers. |
| m2_rededge_v4_competition.py | Competencia de estudio; --cohort. |
| m2_rededge_v4_nested.py | Evaluación anidada del estudio; --cohort. |
| m2_rededge_v4_report.py | Reporte de evidencia del estudio. |
| m2_v4_bundle_candidate.py | Construcción de candidato del protocolo v4. |
| m2_v4_document_result.py | Materialización de evidencia de resultados por --phase. |
| m2_v4_inference.py | Inferencia de referencia v4. |
| m2_v4_nested_overfit_audit.py | Reproducción de ajustes exteriores para auditoría de brecha. |
| m2_v4_new_site_effect.py | Estudio de efecto de nuevos sitios; --min-new, --buffer-km. |
| m2_v4_new_sites.py | Recuperación explícita de sitios; --fetch, --retry-failed. |
| m2_v4_paired_77_ablation.py | Ablación pareada de observaciones incorporadas. |
| m2_v4_scientific_diagnostics.py | Diagnósticos de una --phase determinada. |
| m2_v4_spectral_identity_audit.py | Verificación de identidad espectral. |

No todos los scripts son de solo lectura: los de construcción, competencia, nested, auditoría que reproduce fits y recuperación de nuevos sitios pueden ejecutar operaciones costosas o producir nuevos artefactos. El alcance de sus argumentos y sus guardas debe examinarse antes de invocarlos.

Las representaciones históricas se conservan para trazabilidad. El flujo principal de M2 utiliza su propio contrato de preparación, configuración, competencia y refinamiento.

## 8. Estudios compartidos e integrados

| Ruta | Función |
|---|---|
| scientific/shared/audit_historical_optuna.py | Revisar estudios históricos mediante --historical-results y --output. |
| scientific/shared/preflight_learning_curves.py | Preparar la comprobación de curvas; --output. |
| scientific/shared/verify_historical_inference.py | Verificar inferencias archivadas; --historical-root, --output y --trust-local-bundles. |
| scientific/integrated/m1_new_m2_old_integration.py | Comparación de integración de referencias archivadas M1/M2. |

La integración de referencias mantiene las identidades de los dos artefactos. Los estudios compartidos no alteran la separación entre modelos ni convierten resultados históricos en una nueva validación independiente.

## 9. Contrato de evolución

- Mantener el punto de entrada pequeño y delegar lógica reutilizable.
- Separar argumentos, preparación, ejecución y publicación.
- Identificar las operaciones de lectura, escritura, red y ajuste.
- Conservar contratos de referencia y fallos de manera explícita.
- No crear scripts puente para rutas retiradas.
- No utilizar Markdown como recurso operativo.
- Guardar los productos en las áreas de evidencia correspondientes.

Los tests de layout, seguridad de importación, portabilidad y contratos de scripts verifican estas fronteras. La documentación de un script histórico no constituye una orden para ejecutarlo ni evidencia de que su estudio haya sido certificado.
