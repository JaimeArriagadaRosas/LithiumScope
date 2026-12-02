# Configuración operativa

## 1. Alcance

Los parámetros de `config/` determinan las políticas disponibles para cada operación. Este manual explica sus valores, tipos, efectos y condiciones de modificación. No constituye una segunda fuente de configuración: los valores efectivos son los leídos por el software y registrados en cada ejecución.

Antes de cambiar una política, identificar la operación que la consume, su ámbito científico y las referencias que dependen de ella. No cambiar parámetros mientras una ejecución escribe evidencia.

## 2. Archivos y grupos

| Archivo relativo a config/ | Ámbito |
|---|---|
| app.yaml | Identidad, rutas declaradas y reproducibilidad. |
| resources.yaml | Presupuestos de cómputo. |
| logging.yaml | Observabilidad y política de registros. |
| distribution.yaml | Distribución de modelos. |
| prediction.yaml | Interpretación predictiva. |
| demonstration.yaml | Casos, selección de modelos y escenas. |
| models/model_1/data.yaml | Fuentes y preparación M1. |
| models/model_1/training.yaml | Competencia M1. |
| models/model_1/fine_tuning.yaml | Referencias y refinamiento M1. |
| models/model_2/data.yaml | Manifest, población y calidad M2. |
| models/model_2/imagery.yaml | Adquisición y representación de imágenes. |
| models/model_2/training.yaml | Competencia y validación M2. |
| models/model_2/fine_tuning.yaml | Refinamiento y evaluación final M2. |
| model_2_frozen_spatial_folds_706.json | Asignaciones de referencia congeladas. |

Los grupos lógicos model_1 y model_2 reúnen sus archivos de datos y entrenamiento, incluyendo imagery para M2. Los grupos de fine-tuning son independientes. El lector rechaza claves duplicadas, versiones de esquema incompatibles y secciones físicas incorrectas. La validación general no sustituye las comprobaciones científicas de cada consumidor.

## 3. Procedimiento de edición

1. Finalizar las operaciones activas.
2. Confirmar que el workspace y los archivos corresponden al entorno que se pretende utilizar.
3. Conservar una copia identificada de la configuración anterior fuera de los grupos de configuración consumidos.
4. Editar únicamente los campos admitidos, manteniendo `schema_version: 1`.
5. Comprobar tipos, rangos y relaciones entre parámetros.
6. Verificar el estado del entorno y el preflight de la operación.
7. Si se trata de una modificación científica, registrar una nueva identidad cuando corresponda.
8. Revisar la configuración efectiva y los hashes guardados por la ejecución.

YAML distingue cadenas, números, booleanos, listas, mappings y null. No convertir valores numéricos en cadenas arbitrariamente. Mantener indentación consistente y no duplicar una sección para intentar sobrescribirla.

El workspace efectivo se resuelve mediante LITHIUMSCOPE_HOME, checkout reconocido o directorio local de instalación. Las rutas relativas se interpretan con respecto a la raíz correspondiente. No modificar app.paths esperando mover automáticamente las constantes de rutas del programa.

### 3.1. Comprobar que se leen las configuraciones

Desde el intérprete que contiene el paquete:

```text
python -c "from lithiumscope.core.configuration.loading import load_config; print(sorted(load_config('model_1')))"
python -c "from lithiumscope.core.configuration.loading import load_config; print(sorted(load_config('model_2')))"
```

Estos comandos comprueban lectura y estructura; no prueban disponibilidad de datos ni validez de todas las combinaciones de parámetros.

## 4. Configuración transversal

Los valores mostrados en las tablas son los defaults versionados de la revisión documental. En un workspace instalado pueden existir valores distintos. Consultar el archivo efectivo antes de iniciar la operación.

### 4.1. app.yaml

| Campo | Valor | Función y efecto |
|---|---|---|
| app.name | LithiumScope | Identidad declarada. |
| app.version | 0.3.0 | Versión declarada, no ID de modelo. |
| app.random_seed | 42 | Semilla declarada e identidad científica; los modelos poseen semillas específicas. |
| app.prefer_gpu | true | Preferencia declarada; el comando de entrenamiento solicita GPU y fine-tuning solicita CPU explícitamente. |
| paths.* | data, models, results, logs | Nombres declarados; core/paths.py gobierna la resolución real. |
| reproducibility.capture_package_versions | true | Política declarada de captura. |
| reproducibility.capture_git_commit | true | Política declarada de procedencia. |
| reproducibility.deterministic_torch | true | Política declarada de determinismo; no garantiza igualdad bit a bit. |

No utilizar estos campos para cambiar arbitrariamente versiones de bundles, desactivar captura de evidencia o mover datos. Los parámetros declarativos no gobiernan necesariamente todas las rutas de ejecución.

### 4.2. resources.yaml

| Campo | Valor | Tipo / efecto |
|---|---:|---|
| max_cpu_fraction | 0.75 | Fracción de hilos disponibles destinada al plan. |
| minimum_workers | 1 | Entero positivo; mínimo sujeto a capacidad. |
| max_parallel_tasks | 1 | Entero; limita tareas simultáneas. |
| parallel_level | algorithm | Nivel de paralelismo autorizado. |
| allow_batched_optuna | false | Booleano; opt-in para protocolo batched. |
| max_ram_fraction | 0.60 | Fracción de memoria disponible destinada al trabajo. |
| max_vram_fraction | 0.75 | Fracción de VRAM disponible. |
| monitor_interval_seconds | 2.0 | Intervalo positivo de muestreo. |

El plan efectivo considera disponibilidad, estimaciones de RAM/VRAM, compatibilidad y número de tareas. No garantiza usar exactamente una fracción de CPU en cada momento. Un cambio en la política de recursos puede afectar la firma de reanudación.

Ejemplo de ajuste conservador **ilustrativo**, no cambio de defaults:

```yaml
resources:
  max_cpu_fraction: 0.50
  minimum_workers: 1
  max_parallel_tasks: 1
  parallel_level: algorithm
  allow_batched_optuna: false
  max_ram_fraction: 0.50
  max_vram_fraction: 0.75
  monitor_interval_seconds: 2.0
```

Este fragmento debe integrarse en el archivo completo con su versión de esquema. Reducir concurrencia o memoria no autoriza reducir folds o presupuesto científico. Si una tarea individual no cabe, se debe resolver la limitación de hardware o política, no omitir datos silenciosamente.

### 4.3. logging.yaml

| Campo | Valor | Función |
|---|---|---|
| file_level | INFO | Nivel de registro técnico. |
| console | false | Configuración de emisión del logger a consola; no elimina la interfaz del menú. |
| console_level | ERROR | Nivel del handler de consola cuando corresponde. |
| max_bytes | 5242880 | Umbral de rotación de archivos, en bytes. |
| backup_count | 5 | Número de copias de rotación. |
| retention_days | 14 | Horizonte declarado de retención. |
| error_retention_days | 30 | Horizonte declarado de errores. |
| capture_warnings | true | Política declarada de captura de warnings. |
| spinner_interval_seconds | 0.25 | Intervalo declarado de presentación. |

La política de retención no equivale a una orden de borrar sesiones científicas. La captura de advertencias y los intervalos de spinner tienen mecanismos específicos de Runtime; modificar estos campos no garantiza cambiar todo comportamiento. No presentar parámetros declarados como controles efectivos sin comprobar sus consumidores.

### 4.4. distribution.yaml

| Campo de github | Valor | Efecto |
|---|---|---|
| repository | JaimeArriagadaRosas/LithiumScope | Repositorio consultado. |
| api_base | https://api.github.com | Base de API. |
| tag_prefix | lithiumscope-training_ | Prefijo de tags de modelos. |
| asset_suffix | -artifacts.zip | Sufijo de asset admitido. |
| request_timeout_seconds | 60 | Límite temporal de solicitudes. |
| max_releases | 20 | Límite de catálogo solicitado. |
| max_asset_size_mb | 2048 | Límite configurado de tamaño. |

No desactivar validación TLS ni aumentar límites sin revisar el origen. Un catálogo remoto o local no certifica por sí solo integridad del ZIP.

### 4.5. prediction.yaml

| Campo de interpretation | Valor | Interpretación |
|---|---:|---|
| applicability_warning_fraction | 0.25 | Referencia declarada de fracción fuera de perfil. |
| model_2_classification_threshold | 0.50 | Fallback de interpretación integrada cuando falta umbral operativo. |
| model_2_priority_medium | 0.40 | Límite declarado de prioridad media. |
| model_2_priority_high | 0.70 | Límite declarado de prioridad alta. |

Los predictores actuales aplican directamente los cortes 0.25, 0.40 y 0.70 en sus contratos. No asumir que cambiar estos valores altera la inferencia individual. El umbral aprendido del bundle tiene precedencia para clasificación cuando existe; no confundirlo con categorías visuales.

### 4.6. demonstration.yaml

| Campo | Valor / finalidad |
|---|---|
| cases_path | examples/integrated_demo/cases.csv |
| source_name, source_repository, source_commit, source_path, source_license | Identidad de la fuente versionada; conservar coherencia con el archivo. |
| sentinel_datetime | 2024-01-01/2025-12-31 |
| imagery_cache_dir | data/interim/model_2/integrated_demo |
| candidate_models.model_1 | latest_local_candidate |
| candidate_models.model_2 | latest_local_candidate |

La selección latest_local_candidate requiere un candidato pendiente local con evidencia de integridad. Puede utilizarse un run_id explícito admitido; un valor null por grupo solicita el modelo activo a través del contrato de carga. No modificar el registro activo para realizar una demostración experimental. Comprobar en el manifest cuál fue el artefacto realmente usado.

## 5. Modelo 1

### 5.1. Fuentes y preparación

| Campo en data.yaml | Valor de referencia | Efecto |
|---|---|---|
| data_sources.base.key | mamani09_public_mirror | Identidad de fuente base. |
| data_sources.georoc.enabled | true | Incorporación configurada de GEOROC. |
| input_glob | data/raw/model_1/georoc/*.csv | Archivos originales de GEOROC. |
| harmonized_path | data/interim/model_1/georoc_harmonized.csv | Producto de armonización. |
| combined_path | data/processed/model_1/training_combined.csv | Dataset combinado. |
| frozen_combined_sha256 | SHA-256 registrado | Identidad de datos congelados; no regenerar arbitrariamente. |
| audit_path | data/processed/model_1/source_merge_audit.json | Evidencia de conciliación. |
| chunksize | 100000 | Tamaño de bloque de ingesta. |
| allowed_material_types | WHOLE ROCK | Material admisible. |
| minimum_predictors | 8 | Cobertura mínima declarada. |
| iron_total_mode | feot_equivalent | Política de equivalencia de hierro total para GEOROC. |

| Campo de data | Valor | Efecto |
|---|---|---|
| preparation_version | 2 | Contrato de preparación. |
| preprocessing_policy | stable_v1 | Política de preprocesamiento de entrenamiento. |
| target_candidates | Li_icpms | Objetivo admisible. |
| quality_column_candidates | SUM (no water), SUM(no water), SUM (water) | Alias de total geoquímico. |
| quality_min / quality_max | 94 / 102 | Límites de calidad configurados. |
| target_lower_quantile / target_upper_quantile | 0.025 / 0.975 | Cuantiles diagnósticos; no recorte previo general de target. |
| include_age | false | Exclusión fija de edad en el contrato vigente. |
| age_max_missing_fraction | 0.50 | Referencia de cobertura de edad; no seleccionar usando TEST. |
| target_zero_policy | retain | Conservar ceros conforme a la política. |

Cambiar iron_total_mode, fuentes, filtros o preparación puede cambiar la población y las características. No convertir FeOT a Fe2O3 indiscriminadamente fuera de la política específica de origen.

### 5.2. Competencia ordinaria

| Campo en training.yaml | Valor | Efecto |
|---|---|---|
| model.algorithms | random_forest, xgboost, svm, tabnet, hist_gradient_boosting, catboost | Familias competitivas. |
| validation.outer_folds | 5 | Folds exteriores. |
| validation.inner_folds | 5 | Folds de ajuste interior. |
| validation.random_seed | 42 | Identidad de partición. |
| validation.prefer_spatial_groups | true | Preferencia del contrato espacial general. |
| validation.allow_random_fallback | false | No permitir fallback espacial implícito. |
| validation.spatial_group_degrees | 0.5 | Tamaño de agrupación espacial declarada. |
| optimization.enabled | true | Búsqueda configurada. |
| optimization.treatment_search_profile | refinement_v1 | Perfil de búsqueda de tratamientos. |
| optimization.n_trials | 20 | Presupuesto general. |
| optimization.per_algorithm_trials | tabnet: 8, catboost: 12 | Presupuestos particulares. |
| optimization.pruning | enabled, startup_trials: 4, warmup_folds: 2 | Poda de búsquedas. |
| competition.target_transforms | identity: all | Política vigente de familias, distinta de estudios históricos log1p. |
| competition.primary_metric | rmse | Métrica primaria. |
| competition.tie_breakers | mae, r2 | Criterios secundarios. |
| competition.winner_rule | lowest_mean_outer_cv_rmse | Regla declarada de selección. |
| baseline.strategies | mean, median | Controles de referencia. |
| baseline.minimum_rmse_gain_ppm | 0.0 | Ganancia mínima declarada. |
| robustness.physical_scenarios_enabled | true | Escenarios sintéticos de diagnóstico. |

La configuración espacial general coexiste con la política reducida ordinaria. La asignación realmente ejecutada debe consultarse en el run.

| Campo de reduced_training | Valor |
|---|---|
| enabled | true |
| cohort_targets | null, 2700, 2400 |
| reference_rows | 2043 |
| academic_rmse_target | 5.361 ppm |
| academic_r2_target | 0.499 |

El valor null identifica la variante sin objetivo de balance por cantidad. Estos objetivos son referencias académicas de comparación, no tolerancias geológicas ni autorización de publicación.

Las guardas de development_gate incluyen límites de razón de RMSE del peor fold, fracción de victorias (0.6), MAE y sesgo de concentraciones altas y sesgo por fuente. Los límites de razones declarados son 1.0. No relajarlos a posteriori porque un candidato haya fallado.

### 5.3. Fine-tuning

| Sección | Valores o función |
|---|---|
| spatial | m1_spatial_local_v1; 5 folds exteriores, 5 interiores, seed 42, 16 trials por fold. |
| search_spaces | refinement_v1, radio lineal 0.25, factor logarítmico 2.0. |
| objective | Cuantil de cola 0.9, pesos RMSE/cola MAE/MAE 0.65/0.25/0.10 y piso 1 ppm. |
| pruning | 4 trials iniciales y 2 folds de calentamiento. |
| academic | 5 × 5 folds, seed 42, 16 trials por fold, poda específica. |
| treatments | Variantes de RF, HGB y CatBoost fijadas para el estudio espacial. |
| extrapolation | Ridge con alphas 1, 10, 100; identity/log1p; experimental_only. |
| robustness | Seeds 42, 43, 44; tolerancia 1e-8. |
| references | Identidades de run y diagnóstico de referencia. |
| candidate | Referencia ordinaria, firma, SHA de fuente, evidencias y presupuestos XGBoost/HGB. |
| candidate.tail_refinement | Identidad y estrategias de ponderación de cola. |
| candidate.rmse_refinement | Identidad, 16 trials por brazo y objetivos de regresión alternativos. |
| candidate.domain_refinement | Dominio 6–43 ppm, referencia de 681 filas, 16 trials por fold e identidad precedente. |

El camino actual de consola utiliza el refinamiento académico de dominio, no ejecuta todas las secciones históricas en secuencia. No intercambiar valores de una campaña con otra. Los hashes en references/candidate y evidencias son contratos congelados, no parámetros libres que se deban editar ante un error.

## 6. Modelo 2

### 6.1. Datos

| Campo de training en data.yaml | Valor / contrato |
|---|---|
| target_zero_policy | retain |
| targeted_preparation.enabled | true |
| targeted_preparation.max_new_per_group | 8 |
| targeted_preparation.max_new_per_publication | 10 |
| targeted_preparation.minority_ratio | 0.75 |
| targeted_preparation.max_synthetic_fraction | 0.25 |
| targeted_preparation.max_parent_uses | 4 |
| manifest_path | data/processed/model_2/training_manifest.csv |
| partial_manifest_path | data/processed/model_2/training_manifest.partial.csv |
| failures_path | data/processed/model_2/training_failures.csv |
| feature_cache_path | data/processed/model_2/sentinel_features.csv |
| image_cache_dir | data/raw/model_2/sentinel2/patches |
| spectral_v4.enabled / feature_count | true / 170 |
| spectral_v4.historical_706 / expanded_783 | Referencias de cohortes de representación. |
| frozen_expected_rows | 706 |
| frozen_manifest_sha256 | Hash exacto del manifest congelado. |
| expansion.enabled | false |
| sample_id_column | sample_id |
| lithium_column | Li_icpms |
| spatial_group_column | spatial_group |
| spatial_group_degrees | 0.5 |
| minimum_samples | 50 |

La expansión desactivada no convierte sus recursos en material eliminado. Su configuración contiene auditoría de origen, rutas de estado y parches, manifest de salida y caché, objetivo de 80 muestras nuevas, mínimo de 40, máximo de 10 por publicación, límite 100.6 ppm, 25% de nubosidad de escena, 0.25 de fracción nubosa de parche y 18 fallos consecutivos. Activarla constituiría una nueva política de población, no una reparación de fuente congelada.

| Campo de quality_training | Valor |
|---|---|
| enabled | true |
| minimum_joint_valid_fraction | 0.95 |
| inventory_path | results/model_2/experiments/representation/sentinel_methodology/inventory/local_patch_inventory_783.csv |
| policy | train_only_preserve_all_outer_test |

La preparación dirigida conserva la separación TRAIN/TEST. No retirar casos exteriores por un ajuste de calidad de TRAIN ni alterar la referencia congelada.

### 6.2. Imágenes

| Campo en imagery.yaml | Valor | Efecto |
|---|---|---|
| provider | earth_search | Proveedor. |
| stac_url | https://earth-search.aws.element84.com/v1 | Catálogo STAC. |
| collection | sentinel-2-l2a | Colección. |
| datetime | 2020-01-01/.. | Ventana de búsqueda. |
| cloud_cover_max | 35 | Porcentaje máximo declarado de nube de escena. |
| search_limit | 20 | Límite de resultados. |
| request_timeout_seconds | 60 | Timeout de solicitudes. |
| max_retries | 3 | Reintentos. |
| scene_cache_decimals | 4 | Precisión de identidad de caché. |
| max_consecutive_sample_failures | 10 | Límite de fallos consecutivos. |
| checkpoint_every / progress_every | 10 / 25 | Frecuencias de checkpoint y progreso. |
| patch_size_m / patch_pixels | 640 / 32 | Ventana física y tamaño. |
| bands | red, green, blue, nir, swir16, swir22 | Orden canónico de seis bandas base. |
| accepted_extensions | .tif, .tiff, .npy | Formatos declarados. |
| normalize_per_band | false | Política de normalización. |
| nodata_fill | median | Política declarada de tratamiento. |

El contrato de entrada de nuevos candidatos exige 640 m, 32 × 32 píxeles y resolución de 20 m para las seis bandas base. Cambiar el YAML no convierte un parche incompatible en válido. El bloque adicional red-edge conserva su propia procedencia y escala.

### 6.3. Entrenamiento y calibración

| Campo en training.yaml | Valor |
|---|---|
| model.algorithms | random_forest, extra_trees, hist_gradient_boosting, xgboost, catboost, svm_rbf |
| model.target_mode | high_lithium_quantile |
| model.high_lithium_quantile | 0.75 |
| model.fixed_threshold_ppm | null |
| model.random_seed | 42 |
| validation.folds / inner_folds | 5 / 3 |
| validation.prefer_spatial_groups | true |
| validation.anchor_legacy.enabled | true |
| validation.anchor_legacy.folds_file | config/model_2_frozen_spatial_folds_706.json |
| validation.anchor_legacy.folds_sha256 | Hash congelado de asignaciones. |
| optimization.treatment_search_profile | targeted_refinement_v2 |
| optimization.random_forest_search_profile | regularized_v3 |
| optimization.extra_trees_search_profile | regularized_v2 |
| optimization.calibration_policy | legacy |
| optimization.n_trials | 12 |
| optimization.per_algorithm_trials | RF 16, ET 12, CatBoost/HGB/SVM-RBF 10. |
| optimization.pruning | enabled, 3 startup trials, 2 warmup folds. |
| decision_threshold.policy | grouped_development_oof |
| decision_threshold.objective | balanced_accuracy |
| decision_threshold.fallback | 0.50 |
| competition.primary_metric | roc_auc |
| competition.tie_breakers | average_precision, balanced_accuracy |
| competition.winner_rule | highest_cross_validated_roc_auc |
| release_gate.min_roc_auc_gain_over_baseline | 0.02 |
| release_gate.min_average_precision_gain_over_baseline | 0.02 |
| baseline.strategy | prior |
| prospective_evaluation.enabled | false |
| prospective_evaluation.trusted_local_bundles | false |
| prospective_evaluation.plan_path | data/independent/model_2/reservation_plan.json |

El cuantil geoquímico construye etiquetas; el umbral operativo decide clase a partir de score. Cambiar ambos después de observar evaluación exterior invalida la comparación. No utilizar el fallback como un mecanismo para eludir un umbral aprendido.

### 6.4. Fine-tuning y evaluación final

| Campo | Valor |
|---|---|
| reference.run_id | Referencia de competencia fija. |
| refinement.algorithms | random_forest, extra_trees |
| refinement.trials | 12 |
| ap_lift_weight / gap_penalty / stability_penalty | 0.10 / 0.15 / 0.10 |
| calibration_min_brier_gain | 0.002 |
| calibration_max_auc_loss / max_ap_loss / max_ba_loss | 0.01 / 0.02 / 0.01 |
| target_auc / target_ap / target_gap | 0.65 / 0.40 / 0.20 |
| bootstrap_repetitions | 320 |
| final_evaluation.enabled | true |
| final_evaluation.refined_run | Referencia refinada fija. |
| geographic_weights | 0.0, 0.25, 0.50, 0.75 |
| auc_tolerance / ap_tolerance | 0.015 / 0.015 |
| brier_tolerance / operating_ba_tolerance | 0.010 / 0.025 |
| min_auc_gain / min_ap_gain / min_operating_gain | 0.005 / 0.010 / 0.015 |
| historical_ap_tolerance | 0.010 |

Estas políticas delimitan evaluación de desarrollo. No habilitan por sí solas promoción ni evaluación ciega. El peso geográfico debe seleccionarse dentro del protocolo autorizado; no ajustarlo sobre TEST para aumentar una cifra retrospectiva.

## 7. Efectos sobre ejecuciones y recuperación

| Modificación | Qué comprobar |
|---|---|
| Solo presentación | Verificar si el campo interviene realmente en la firma. |
| Recursos | Compatibilidad del plan y del fingerprint. |
| Fuente o hash | Identidad de población, manifest y preparación. |
| Features / representación | Esquema, caché, transformaciones y artefacto. |
| Folds / semillas | Asignaciones y validez de checkpoints. |
| Optimización / tratamientos | Presupuesto, protocolo y comparabilidad. |
| Referencia de refinamiento | Todos los contratos y hashes requeridos. |
| Configuración de inferencia | Precedencia del esquema persistido frente a YAML vivo. |

No editar una configuración congelada dentro de un run para que se ajuste al estado del workspace actual. Si se necesita una política distinta, conservar la ejecución anterior y registrar la nueva. Las discrepancias entre parámetros declarativos y consumidores se diagnostican; este manual no modifica la configuración ni sus implementaciones.
