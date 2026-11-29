# M1 — cierre de fase 6 y continuidad aprobada (29/11/2026)

Campaña concluida sin candidato espacial elegible ni candidato académico que cumpla ambos objetivos. No repetir automáticamente ni promover. Rama feat/m1-fine-tuning, sin conexión remota, workflows de trabajo desactivados, sin merge ni release. La aprobación comprende las correcciones y el plan; una nueva campaña requiere identidad, hipótesis, presupuesto y autorización explícitos.

## Evidencia y arquitectura

Finetuning.zip SHA-256 f9e31fa17f8f0af6605a14b9c410c70c1b726fa61a340dbd59aefe2453a09a65; ejecución original 562fe83b376269c432cd7557260aa519235e2007. 361 archivos: 360 de los siete directorios y mutex. 30 SQLite íntegros, 48 salidas selladas y 49 referencias internas verificadas. 89 referencias externas no incluidas, no necesariamente ausentes localmente. Faltan operation.log y resources.jsonl de los dos protocolos. No subir el ZIP ni datos privados.

Ubicaciones relativas a results/model_1/fine_tuning:

| Identidad | Destino |
|---|---|
| preflight_02c2a7d8d05463dd (utilizado) | preflights/preflight_02c2a7d8d05463dd |
| preflight_d34a12ecef829f21 (histórico) | preflights/preflight_d34a12ecef829f21 |
| preflight_ef79235640c5a09e (histórico) | preflights/preflight_ef79235640c5a09e |
| diagnosis_20261128T181658Z_b30f7f5e | diagnostics/diagnosis_20261128T181658Z_b30f7f5e |
| spatial_37cbd70d2459084cb71c | runs/spatial/spatial_37cbd70d2459084cb71c |
| academic_887354853c592391bf3f | runs/academic/academic_887354853c592391bf3f |
| summary_a88d9481e442af0ebd79 | summaries/summary_a88d9481e442af0ebd79 |

Preflights con firmas distintas: no son duplicados. Layout v2 separa también parameters/; conserva campaign.mutex. Productores y lectores adaptados. Registro de reubicaciones traduce siete identidades históricas sin alterar manifiestos/checkpoints. Bloquear ejecución si hay evidencia plana o identidad incompatible.

## Hallazgos científicos

| Modelo espacial | RMSE medio | RMSE global | MAE global | R² global | Delta SSE vs fase 5 |
|---|---:|---:|---:|---:|---:|
| RF | 81.1070 | 149.7251 | 15.2939 | .1603 | -2.662e6 |
| HGB | 81.9233 | 150.6637 | 15.1312 | .1498 | +9.044e5 |
| CatBoost | 82.2439 | 145.4865 | 16.2126 | .2072 | +2.064e6 |
| Ridge químico | 113.5221 | 152.9116 | 24.5350 | .1242 | +6.361e5 (vs RF) |

Solo RF reduce SSE global vs equivalente fase 5. Ninguno supera las guardas. RF reciente: RMSE global 141.51. Árboles fallan guardas de cola y extremos frente a HGB canónico y RF reciente; también RMSE global frente a RF reciente. CatBoost falla MAE global frente a RF archivado y reciente. No relajar criterios para nominar.

Fold 5: 2736 TRAIN, 684 TEST; máximos 696 vs 4160 ppm; percentil 99 208.6 vs 1401.1. Nueve observaciones GEOROC (g_151_218 y g_152_218), 0.26% de cohorte, explican 97.40%/97.35%/96.59% SSE global RF/HGB/CatBoost. Fold 5 concentra 97.5–98.4% del SSE de árboles. Fold 3: máximo TRAIN 4160, TEST 696; g_151_219 concentra 94.8% SSE RF del fold. Diferenciar extrapolación de etiqueta de desplazamiento químico/grupal; no excluir observaciones por error ni reorganizar folds retrospectivamente.

Ridge directo: alpha 100 en 5/5; fold 5 RMSE 302.44, falla en folds 1–3; sensibilidad física máxima +81.14 ppm RMSE. Mantener experimental, fuera de nominación principal. El camino histórico conserva sus cálculos; separar el presupuesto Ridge para una nueva identidad, no repetir fase 6.

| Académico | RMSE medio ppm | R² medio |
|---|---:|---:|
| OASIS (681 filas) | 5.361 | .499 |
| Ridge histórico (distinto de Ridge directo) | 7.195736 | .616674 |
| HGB histórico | 7.239729 | .611629 |
| HGB fase 6 | 7.593259 | .574827 |
| CatBoost fase 6 | 7.629008 | .572953 |
| RF fase 6 | 7.799310 | .553190 |

Superado R², no RMSE ni mejores controles internos. HGB nuevo necesita reducir 29.4% RMSE para alcanzar referencia. 3263 filas vs 681; 16 trials/fold vs 100 reportados. No afirmar equivalencia o superioridad estadística.

480 intentos terminales: 377 completos, 103 podados, 0 fallidos. 2127 evaluaciones interiores de árboles (1069 espaciales, 1058 académicas). 6/15 mejores trials espaciales y 9/15 académicos en último cuarto. 320 perturbaciones, reproducción semilla base. RF espacial rare_group_sqrt 5/5; HGB 1 sqrt, 2 rare_group_bounded_log, 2 bounded_log; CatBoost 2 no_coordinates, 2 rare_group_nonnegative, 1 nonnegative. Frecuencia no demuestra causalidad.

## Plan y condiciones de cierre

| ID | Estado | Intervención y criterio |
|---|---|---|
| A16 | Publicado, pendiente local | Layout v2, dry-run, 7 traslados, 360 archivos y hashes, recibo complete, lectura histórica; retirar script solo tras confirmación. |
| A08 | Primera implementación publicada | YAML efectivo M1, presupuesto, objetivo, radio de búsqueda, poda, tratamientos, robustez y referencias; preservar configuración fase 5. Validar localmente. |
| A05 | Primera implementación publicada | YAML inválido, duplicados, tipos y secciones; completar matriz semántica general. |
| A03/A04/A06/A07/A11 | Pendiente | Inventario clave-consumidor-efecto-firma-prueba, versiones de dependencias, retirar aliases tras migrar consumidores, logging/retención, versión única, GPU, rutas y demostración. |
| B01–B05 | Auditados archivos recibidos, informe reproducible implementado | Ejecutar auditoría cero fits, verificar insumos externos, logs y coste. |
| B07 | Pendiente evidencia | Diagnóstico de nueve observaciones y grupo fold 3: muestra/publicación, material/mineralogía, unidad/método, censura, duplicados, cobertura química, dominio. |
| B08 | Pendiente B07 | Ampliación independiente: procedencia, licencia, solapamiento, representatividad. No introducir etiquetas sintéticas ni fuentes descartadas por defecto. Mantener referencia original. |
| B09 | Diseño condicionado B07/B08 y logs | RF/HGB/CatBoost prioritarios. Ablaciones pequeñas de ponderación, raíz/log, coordenadas, regularización, parámetros y particiones controlados; selección TRAIN-only. Comparaciones pareadas por grupo y cola; presupuestos adaptativos con límites y criterio de convergencia/coste. Separar protocolo académico. |
| B10 | Nueva campaña no autorizada | Nueva identidad, rangos, tratamientos, objetivos, guardas, cohortes, presupuesto y Ridge separado. Autorizar expresamente antes de ejecutar. |
| B06 | Espera elegible | Fase 7: validación independiente, paridad carga/inferencia, estabilidad; no fit final/promoción si guardas fallan. |
| A01–A03/A10/A12–A15 | Pendiente local | Consola, rutas, pruebas focalizadas e integrales, dependencias, almacenamiento, wheel/sdist y nueve defaults. |
| H01/H02/C01/D01/D02 | Aplazados | Histórico, M2, integración, empaquetado definitivo. |

Primero diagnóstico químico y evidencia faltante; luego decisiones de tratamiento y refinamiento. No eliminar otros algoritmos del software por priorizar tres. No usar OOF exterior ya observado para nueva selección supuestamente independiente. No inventar presupuesto definitivo antes de logs y evaluación.

## Ejecución local aprobada (cero fits)

Desde raíz del checkout, detener escritores de LithiumScope:

```powershell
git pull --ff-only
python scripts/maintenance/recovery/migrate_fine_tuning_phase6.py
python scripts/maintenance/recovery/migrate_fine_tuning_phase6.py --apply --confirm-idle
python -m lithiumscope.cli.training.refinement_summary summary_a88d9481e442af0ebd79
python -m lithiumscope.model_1.fine_tuning.diagnostics.phase6_audit
python -m pytest tests/scientific/refinement tests/functional/cli/test_fine_tuning_menu.py tests/functional/cli/test_refinement_console.py tests/architecture/contracts/test_config_schema.py tests/unit/utilities/test_wheel_defaults.py -q
```

Ante discrepancia en dry-run/apply, detener y revisar salida; no forzar limpieza. Conservar recibo y entregar el nuevo diagnóstico y logs de ambas operaciones. El diagnóstico escribe un nuevo directorio en diagnostics/, sin modificar los sellados. No elegir 2 → 2 → 1 para otra campaña. Validación integral posterior: scripts/validation/run_tests.py --preflight --coverage -- -q.

Logs solicitados:
- logs/sessions/session_20261129T123440_065565Z_0314e3e9f9/operations/model_1_spatial_refinement_20261129T123616_557597Z_b2b6b88c2f/{operation.log,resources.jsonl}
- logs/sessions/session_20261129T123440_065565Z_0314e3e9f9/operations/model_1_academic_refinement_20261129T133643_446517Z_d9c00d666d/{operation.log,resources.jsonl}

Los hashes externos exactos están en summary.json. No compartir archivos privados innecesarios. Reorganización b0dc640; configuración a638649; consumo/preboot/decisión 04bf374. Cambios publicados no equivalen a pruebas locales aprobadas. No declarar cierre M1.

## Actualización: ejecución local posterior a migración

Migración complete (360/360), lectura de resumen y diagnóstico `diagnosis_phase6_7e0830a17a25ca013bd3` correctos. Todas las referencias externas se verificaron en origen; logs recibidos y hash coincidente. El script temporal fue retirado en 71b6d1d; los comandos históricos de migración anteriores no deben ejecutarse otra vez. Consultar [seguimiento de validación](M1_FASE6_VALIDACION_POST_MIGRACION_20261129.md) para resultados, coste, incidencias y próximos pasos.
