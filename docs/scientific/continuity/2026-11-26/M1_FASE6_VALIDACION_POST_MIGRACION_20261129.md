# M1 — validación posterior a migración y coste de fase 6

Fecha: 29/11/2026. Evidencia del usuario: recibo migration_phase6_20261129.json (complete, 360 archivos, payloads intactos), consola de lectura, report.json y manifest.json del diagnóstico, operation.json/log/resources.jsonl espacial y académico, paquete de logs de validación y JUnit. El SHA-256 del informe coincide con su manifiesto: a3df3c7e9262da7deb112960c56d969bc31e31a5ae419a679c5db9592b4c6f28. Diagnóstico local complete, 184 entradas verificadas, cero sin resolver, cero fits. Los cuatro archivos operation.log/resources.jsonl coinciden con los hashes registrados. No es necesario solicitar de nuevo las 89 referencias externas por integridad; sí consultar contenidos específicos para B07.

## Validación del software

Commit 06fdc6e: 1556 casos, 1545 aprobados, 7 fallos, 4 omitidos, 0 errores, 60.25% cobertura, 336/336 módulos; arquitectura OK (máximo 20 archivos), 27 rutas protegidas sin cambios, 143 criterios con evidencia asociada aprobada, 18 con fallos y 5 incompletos. No equivalen a cierre científico.

Correcciones publicadas 71b6d1d: referencias de scripts en pruebas y menú, contrato de dispatch M1 actualizado (mock del punto real de entrada, sin entrenar), parser numérico de Optuna (puntuación final, exponentes y presupuesto variable), test de eliminación de excepciones de tamaño, eliminación de texto con ruta local histórica en reporte M2, clasificación semántica de patrones re.compile como advertencias de revisión sin ocultar rutas operativas literales. El primer audit de portabilidad encontró 6 errores (cinco patrones y una ruta textual) y 866 avisos. No se certifica nueva suite hasta ejecución local. No reintroducir archivos legacy.

Script temporal retirado tras comprobar migración y consumidores. Se conserva registro de reubicaciones y recibo local. No ejecutar migración otra vez.

## Coste

| Etapa | RF s | HGB s | CatBoost s | Total protocolo s |
|---|---:|---:|---:|---:|
| Espacial | 707.16 | 966.25 | 1576.53 | 3625.031 |
| Académica | 1083.70 | 962.23 | 3690.86 | 5745.954 |

CatBoost consume 56.2% del tiempo de ambos protocolos, con 80 trials por familia y protocolo. No asumir que el coste marginal justifica ampliar todos los presupuestos por igual. RF/HGB conservan prioridad; CatBoost permanece como candidato por su resultado espacial global. Proponer presupuesto incremental por familia, mejora interna marginal, coste y criterio de convergencia predeclarado; sin selección por TEST exterior.

| Recurso | Espacial | Académico |
|---|---:|---:|
| Muestras | 1720 | 2758 |
| CPU mediana sistema % | 69.7 | 76.5 |
| RAM mediana sistema % | 87.5 | 88.5 |
| RAM máxima sistema % | 99.9 | 97.8 |
| RAM disponible mínima bytes | 20701184 | 368254976 |
| RSS máximo proceso bytes | 723361792 | 616562688 |
| Muestras RAM >=95% | 30.4% | 0.65% |

Sin errores ni advertencias en logs de operación. Señales de saturación CPU y RAM. La RAM total no equivale al RSS del proceso. Mantener ejecución secuencial, evaluar guardas de memoria disponible y telemetría; no aumentar concurrencia ni atribuir causalidad del tiempo a la RAM sin experimento controlado.

## Diagnóstico B07 — evidencia parcial

OOF original: nueve extremos de fold 5 son muestras GEOROC con identificadores de muestra 2021-MAC-008B, 011B, 025, 038, 039, 040, 045, 046, 048 (prefijo s 2021-MAC-). Li 930–4160 ppm. El grupo g_151_219 del fold 3 contiene 48 observaciones, varias con identificadores SRG y MAC. Las etiquetas y coordenadas sugieren priorizar el dominio Macusani para cotejo; no prueban la publicación ni litología. La auditoría histórica ya registró riesgo de solapamiento de Macusani; no incorporar muestras por similitud de nombre ni duplicar evidencias en TRAIN y TEST.

Insumos dirigidos para B07:
- data/processed/model_1/training_combined.csv
- data/processed/model_1/prepared_versions/bc17c86c78842c3bfde092a3cf0ce91e2fb01b347d13941a56057c15459aff1f/row_audit.csv
- results/model_1/eda/eda_20261128T113124_016337Z_5451af22/tables/outer_chemical_support.csv
- misma carpeta: outer_train_features.csv, outer_band_coverage.csv, target_analytical_review.csv, target_bands_by_publication.csv, target_tails.csv, identity_review.csv, possible_identity_pairs.csv.

Cruzar por identidad de fila y muestra, verificar método/unidad/material/publicación, faltantes y soporte TRAIN por fold, sin reetiquetar ni cambiar cohortes. Solo solicitar registros originales GEOROC si faltan campos de procedencia en estos insumos. B08–B10 permanecen sujetos a resultados B07 y aprobación de nueva identidad. No iniciar entrenamientos. Generalización espacial y comparación académica continúan separadas.

## Próxima operación

Actualizar con git pull --ff-only. Ejecutar validación local con scripts/validation/run_tests.py --preflight --coverage -- -q; no repetir fine-tuning ni migración. Conservar summary, JUnit y portada de verificación. Próxima revisión: completar B07 y pendientes A03/A04/A06/A07/A11/A14, revalidar portabilidad y preparar diseño de ablaciones y búsqueda adaptativa. No se modifican datasets, resultados sellados, modelos, workflows ni main.
