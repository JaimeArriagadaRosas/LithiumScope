# Configuración

## 1. Alcance y responsabilidad

La configuración describe las políticas de ejecución y los contratos científicos que el código admite como entradas declarativas. Su arquitectura separa los valores editables de los procedimientos que los interpretan. No es un contenedor de resultados, estados de entrenamiento o decisiones retrospectivas.

La raíz física es `config/`; los lectores, contratos y distribución de defaults pertenecen a `src/lithiumscope/core/configuration/`. Cada módulo consumidor conserva la responsabilidad de comprobar la semántica de los parámetros que utiliza. El esquema general verifica la forma de la configuración, pero no demuestra que cualquier combinación de valores sea científicamente válida.

## 2. Organización física

```text
config/
├── app.yaml
├── distribution.yaml
├── logging.yaml
├── resources.yaml
├── prediction.yaml
├── demonstration.yaml
├── model_2_frozen_spatial_folds_706.json
└── models/
    ├── model_1/
    │   ├── data.yaml
    │   ├── training.yaml
    │   └── fine_tuning.yaml
    └── model_2/
        ├── data.yaml
        ├── imagery.yaml
        ├── training.yaml
        └── fine_tuning.yaml
```

La estructura comprende trece YAML y un JSON de referencia espacial. Los YAML utilizan `schema_version: 1`. El JSON de particiones congeladas tiene una función distinta: conserva una referencia experimental identificada, no una colección general de hiperparámetros.

| Archivo | Responsabilidad |
|---|---|
| app.yaml | Identidad de aplicación y políticas generales declaradas. |
| distribution.yaml | Consulta y descarga de distribuciones publicadas. |
| logging.yaml | Configuración de salida, niveles y política de registros. |
| resources.yaml | Asignación de recursos y límites de ejecución. |
| prediction.yaml | Política declarada de interpretación predictiva. |
| demonstration.yaml | Identidad de fuentes, casos y recursos de demostración. |
| models/model_1/data.yaml | Fuentes y preparación geoquímica. |
| models/model_1/training.yaml | Validación, familias y selección M1. |
| models/model_1/fine_tuning.yaml | Referencias, objetivos y presupuestos de refinamiento M1. |
| models/model_2/data.yaml | Población, manifest, calidad y preparación M2. |
| models/model_2/imagery.yaml | Contrato de adquisición y representación de imágenes. |
| models/model_2/training.yaml | Validación espacial, clasificación y optimización M2. |
| models/model_2/fine_tuning.yaml | Refinamiento y evaluación final M2. |
| model_2_frozen_spatial_folds_706.json | Referencia congelada de asignaciones espaciales. |

## 3. Contratos lógicos

`core/configuration/layout.py` declara los archivos admitidos, sus secciones exactas y los grupos de lectura. Esta capa evita que el consumidor de un modelo necesite conocer el detalle de la fragmentación física.

| Grupo lógico | Composición |
|---|---|
| app, distribution, logging, resources | Archivo homónimo. |
| prediction, demonstration | Archivo homónimo, con responsabilidades separadas. |
| model_1 | data.yaml + training.yaml de M1. |
| model_1_fine_tuning | fine_tuning.yaml de M1. |
| model_2 | data.yaml + imagery.yaml + training.yaml de M2. |
| model_2_fine_tuning | fine_tuning.yaml de M2. |

La API `load_config("model_1")` entrega un mapping integrado. No concatena arbitrariamente todos los YAML disponibles ni busca overrides por orden de lectura. Las secciones de los archivos constitutivos deben ser disjuntas. Si un campo de entrenamiento se mueve a otro archivo, el contrato físico debe actualizarse explícitamente.

También se admite la lectura de archivos individuales por ruta. Cuando se reconoce una ruta canónica, se verifican las secciones correspondientes; una ruta absoluta externa no equivale a una nueva sección del grupo canónico.

## 4. Resolución del workspace

```mermaid
flowchart TD
    A[Resolver raíz] --> B{LITHIUMSCOPE_HOME}
    B -->|Definido| C[Workspace explícito]
    B -->|No definido| D{Checkout reconocido}
    D -->|Sí| E[Raíz del checkout]
    D -->|No| F[Home local .lithiumscope]
    C --> G[config]
    E --> G
    F --> G
    G --> H[Seleccionar grupo o archivo]
    H --> I[Verificar archivos]
    I --> J[Leer y validar YAML]
    J --> K[Contrato efectivo]
```

La selección de raíz se implementa en `core/paths.py`. Las constantes DATA_DIR, MODELS_DIR, RESULTS_DIR, LOGS_DIR, CONFIG_DIR y CACHE_DIR derivan de PROJECT_ROOT. El path del proceso no determina por sí solo el workspace.

La sección declarativa `app.paths` no reemplaza esas constantes. Para una instalación de wheel, la raíz predeterminada es el directorio `.lithiumscope` del usuario, salvo override explícito. Los paths de configuración relativos se resuelven con la función correspondiente del propietario.

Los artefactos persistidos utilizan referencias portables a su workspace. No deben guardar una dependencia imprescindible hacia un directorio privado absoluto.

## 5. Lectura y validación

| Capa | Implementación | Garantía |
|---|---|---|
| Inventario | layout.py | Conjunto de archivos y secciones físicas. |
| Parsing | loading.UniqueKeyLoader | Carga YAML segura y rechazo de claves duplicadas. |
| Esquema | schema.validate_config | Mapping, versión entera compatible y secciones requeridas. |
| Contrato físico | loading.read_config | Secciones exactas para archivos reconocidos. |
| Composición | loading.read_group | Unión disjunta sin sobrescrituras. |
| Semántica | Consumidores del dominio | Rangos, alternativas, compatibilidad y restricciones específicas. |

La versión del esquema no es la versión del modelo ni de los datos. La validación básica no garantiza que un número de folds sea admisible para una población concreta o que una política experimental sea elegible. Los preflights comprueban esos requisitos en presencia de sus entradas.

Un YAML inválido, una sección desplazada, un archivo ausente o una versión incompatible produce un error explícito. No se aplican valores silenciosos para sustituir secciones obligatorias.

## 6. Configuración transversal

### 6.1. Aplicación, distribución y registros

| Sección y campos | Consumidor o contrato |
|---|---|
| app.name, app.version | Identidad declarativa de aplicación. |
| app.random_seed, app.prefer_gpu | Parámetros declarados; la operación puede tener su propia semilla o preferencia de dispositivo. |
| paths.data, models, results, logs | Nombres de espacios declarados; la resolución efectiva sigue core/paths.py. |
| reproducibility.capture_package_versions, capture_git_commit, deterministic_torch | Intención de reproducibilidad; la firma y el registro de ejecución conservan su propia evidencia. |
| github.repository, api_base, tag_prefix, asset_suffix | Contrato de consulta y selección de releases. |
| github.request_timeout_seconds, max_releases, max_asset_size_mb | Límites de transporte y catálogo. |
| logging.file_level, console, console_level | Niveles y salida de registros. |
| logging.max_bytes, backup_count | Límites de rotación. |
| logging.retention_days, error_retention_days | Política declarada de retención; no permiso general de eliminación. |
| logging.capture_warnings, spinner_interval_seconds | Opciones declaradas de presentación/observabilidad; verificar su conexión efectiva con cada ruta. |

La selección de dispositivo en las entradas vigentes de CLI no se deduce exclusivamente de app.prefer_gpu: el entrenamiento ordinario solicita preferencia GPU y el refinamiento solicita CPU. El parámetro puede formar parte de la identidad de ejecución sin controlar todos los caminos.

### 6.2. Recursos

`resources.yaml` reúne presupuesto y concurrencia. ResourcePolicy es el contrato interpretado por Resources; los límites efectivos dependen de la disponibilidad real y del tipo de trabajo.

| Campo | Función |
|---|---|
| max_cpu_fraction, minimum_workers | Presupuesto de CPU y mínimo de trabajadores. |
| max_parallel_tasks | Límite de tareas simultáneas. |
| parallel_level | Nivel de paralelismo admitido. |
| allow_batched_optuna | Autorización explícita de búsqueda batched. |
| max_ram_fraction, max_vram_fraction | Límites de memoria de host y acelerador. |
| monitor_interval_seconds | Intervalo de muestreo de recursos. |

Una modificación de recursos no autoriza cambiar cohortes, criterios de selección ni presupuesto científico. Si una ejecución tiene contrato de reanudación que incluye recursos, debe verificarse compatibilidad.

### 6.3. Predicción y demostración

| Sección | Campos y contrato |
|---|---|
| interpretation | applicability_warning_fraction, model_2_classification_threshold, model_2_priority_medium, model_2_priority_high. |
| demonstration | cases_path, source_name, source_repository, source_commit, source_path, source_license. |
| demonstration | sentinel_datetime, imagery_cache_dir, candidate_models. |

La política declarada de interpretación debe distinguirse del comportamiento efectivo. En los predictores existen cortes explícitos de aplicabilidad y prioridad; no se debe asumir que editar un valor YAML modifica automáticamente todas las rutas de inferencia. El umbral operativo de un modelo persistido y los cortes de presentación tampoco son intercambiables.

El contrato de demostración identifica casos y procedencia, intervalo de imágenes y candidatos. No es una configuración de ajuste de modelos ni permite sustituir una etiqueta científica por la predicción.

## 7. Modelo 1

### 7.1. Datos y preparación

| Sección o campo | Responsabilidad |
|---|---|
| data_sources.base, georoc | Identidad y configuración de fuentes de entrada. |
| preparation_version, preprocessing_policy | Versión y política de preparación. |
| target_candidates, quality_column_candidates | Resolución de columnas admitidas. |
| quality_min, quality_max | Límites de filtro de calidad. |
| target_lower_quantile, target_upper_quantile | Contrato de recorte declarado. |
| include_age, age_max_missing_fraction | Admisión de edad según política. |
| target_zero_policy | Tratamiento explícito de valores cero en el objetivo. |

La preparación aplica reglas sobre la tabla y conserva evidencia de bajas y transformaciones. Cambiar filtros o columnas cambia la identidad de población. Los cuantiles declarados no deben estimarse utilizando TEST si participan en un procedimiento aprendido de evaluación.

### 7.2. Entrenamiento

| Sección | Campos y función |
|---|---|
| model | algorithms: familias admitidas. |
| validation | outer_folds, inner_folds, random_seed, prefer_spatial_groups, allow_random_fallback, spatial_group_degrees. |
| optimization | enabled, treatment_search_profile, n_trials, per_algorithm_trials, pruning. |
| competition | target_transforms, primary_metric, tie_breakers, winner_rule, development_gate. |
| baseline | enabled, strategies, minimum_rmse_gain_ppm. |
| robustness | physical_scenarios_enabled. |
| reduced_training | enabled, cohort_targets, reference_rows, academic_rmse_target, academic_r2_target. |

La comparación conserva la política de población, particiones, tratamiento y presupuesto. Un objetivo académico, un criterio de selección de desarrollo y una guarda de publicación no son equivalentes. Los controles baseline se evalúan bajo contrato explícito.

### 7.3. Refinamiento

| Sección | Responsabilidad y campos principales |
|---|---|
| spatial | version, outer_folds, inner_folds, seed, trials_per_outer_fold. |
| search_spaces | profile, linear_radius_fraction, log_factor. |
| objective | tail_quantile, rmse_weight, tail_mae_weight, mae_weight, baseline_floor_ppm. |
| pruning | startup_trials, warmup_folds. |
| academic | outer_folds, inner_folds, seed, trials_per_fold y parámetros de poda. |
| treatments | Política específica de familias RF, HGB y CatBoost. |
| extrapolation | alphas, targets, role. |
| robustness | seeds, reproduction_tolerance. |
| references | source_run, diagnosis. |
| candidate | source_run, source_signature, families, radios de búsqueda, source_sha256, evidence y variantes tail/rmse/domain_refinement. |

Las referencias son contratos de identidad, no una autorización para leer cualquier resultado reciente. El refinamiento solo reutiliza evidencia compatible. El camino candidato vigente y los estudios espaciales/académicos conservados no deben mezclarse como si fueran una sola competencia.

## 8. Modelo 2

### 8.1. Datos, calidad e imágenes

| Sección o campos | Responsabilidad |
|---|---|
| training.manifest_path, partial_manifest_path, failures_path | Manifest de entrada, recuperación parcial y fallos. |
| feature_cache_path, image_cache_dir | Espacios de reutilización de características e imágenes. |
| frozen_expected_rows, frozen_manifest_sha256 | Identidad de la población congelada. |
| target_zero_policy, targeted_preparation, spectral_v4, expansion | Políticas de preparación y representación. |
| sample_id_column, lithium_column, spatial_group_column | Campos de identidad, objetivo y grupos. |
| spatial_group_degrees, minimum_samples | Construcción y admisibilidad de población. |
| quality_training.enabled, minimum_joint_valid_fraction, inventory_path, policy | Evidencia y política de calidad de imagen. |

| Campos de imagery | Contrato |
|---|---|
| provider, stac_url, collection, datetime | Proveedor, catálogo, colección y ventana temporal. |
| cloud_cover_max, search_limit | Filtros y límite de búsqueda de escenas. |
| request_timeout_seconds, max_retries | Límites de recuperación. |
| scene_cache_decimals, max_consecutive_sample_failures | Identidad de caché y condición de fallo. |
| checkpoint_every, progress_every | Frecuencia de persistencia y eventos. |
| patch_size_m, patch_pixels | Contrato espacial de ventana y matriz. |
| bands, accepted_extensions | Orden de bandas y formatos. |
| normalize_per_band, nodata_fill | Tratamiento de representación. |

El manifest, el proveedor, la máscara de calidad y el orden de bandas deben corresponder al extractor y al estimador. Editar una dimensión no convierte un artefacto entrenado con otra representación en compatible.

### 8.2. Entrenamiento y calibración

| Sección | Campos y función |
|---|---|
| model | algorithms, target_mode, high_lithium_quantile, fixed_threshold_ppm, random_seed. |
| validation | folds, inner_folds, prefer_spatial_groups, anchor_legacy. |
| optimization | enabled, perfiles de tratamientos y RF/ET, calibration_policy, presupuestos y pruning. |
| decision_threshold | policy, objective, fallback. |
| competition | primary_metric, tie_breakers, winner_rule. |
| release_gate | min_roc_auc_gain_over_baseline, min_average_precision_gain_over_baseline. |
| baseline | enabled, strategy. |
| prospective_evaluation | enabled, trusted_local_bundles, plan_path. |

El umbral geoquímico que construye una etiqueta, el umbral operativo seleccionado sobre scores y las categorías visuales de prioridad tienen contratos diferentes. Las políticas aprendidas deben mantenerse dentro de TRAIN.

### 8.3. Fine-tuning y evaluación final

| Sección | Campos y función |
|---|---|
| reference | run_id de la competencia de referencia. |
| refinement | algorithms, trials, ap_lift_weight, gap_penalty, stability_penalty. |
| refinement (calibración) | calibration_min_brier_gain, calibration_max_auc_loss, calibration_max_ap_loss, calibration_max_ba_loss. |
| refinement (evaluación) | target_auc, target_ap, target_gap, bootstrap_repetitions. |
| final_evaluation | enabled, refined_run, geographic_weights. |
| final_evaluation (guardas) | auc_tolerance, ap_tolerance, brier_tolerance, operating_ba_tolerance, min_auc_gain, min_ap_gain, min_operating_gain, historical_ap_tolerance. |

El peso geográfico se selecciona bajo el protocolo de evaluación admitido, no observando directamente la mejora sobre TEST exterior. La identidad de referencia y candidato refinado debe conservarse. Los criterios de evaluación final no reemplazan la evaluación prospectiva.

### 8.4. Referencia congelada de folds

El JSON model_2_frozen_spatial_folds_706 conserva asignaciones de referencia para comparación con la población histórica. Se utiliza cuando el contrato específico lo requiere. No debe regenerarse para adaptarlo silenciosamente a un manifest diferente ni tratarse como un índice derivado descartable.

## 9. Distribución y reproducibilidad

DEFAULT_CONFIG_FILES establece los archivos que se incorporan al empaquetado. La instalación desde wheel puede copiar defaults desde el paquete hacia el workspace cuando faltan. No se sobrescribe una configuración de usuario existente. Si se reconoce un layout monolítico anterior incompatible, el lector requiere migración explícita y no rellena secciones de forma ambigua.

La configuración efectiva y la identidad del código se conservan con la ejecución. La modificación de un YAML después de entrenar no modifica retroactivamente los parámetros del modelo persistido. Las comparaciones y reanudaciones deben examinar los contratos realmente utilizados, no solo el archivo vigente.

## 10. Verificación y límites

Los contratos de arquitectura comprueban estructura física, esquema, duplicados, compatibilidad de grupos y separación de configuración. Las pruebas científicas comprueban los consumidores de políticas M1/M2 y sus guardas. El éxito del parsing no constituye certificación de elegibilidad científica.

La configuración canónica es una entrada de código; este documento es exclusivamente explicativo. Los valores operativos se mantienen en YAML/JSON, no en ejemplos Markdown ni en copias de parámetros de campañas anteriores.
