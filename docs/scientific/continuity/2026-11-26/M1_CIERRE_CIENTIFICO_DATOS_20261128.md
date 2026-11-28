# M1 — Cierre científico del refinamiento de datos

Fecha: 28/11/2026. Plan aprobado; implementación publicada, ejecución local pendiente.
No modificar producción, M2, el combinado congelado ni los folds históricos.

## 1. Evidencia que motiva el cierre

Evaluación integral anterior: evaluation_20261128T125620_027467Z_e44b6889,
firma 48d847193183bb5f909857888b88fee866d9bd4aeb54041fb31127f19b53cb8f.
240/240 ajustes correctos, nueve archivos de evidencia verificados, 3420
observaciones, 244 grupos, cinco folds exteriores y cinco interiores.
Ninguno de los seis brazos nuevos superó todas las guardas exteriores.
RF con ILR: RMSE 140.338706 frente a 141.510029 del control, MAE
15.689388 frente a 15.900032, RMSE de cola 556.424955 frente a
561.014833. La magnitud del sesgo de cola empeoró 0.031814 ppm y
no fue seleccionado por validación interior en ningún fold.
RF sin categorías: mejora RMSE en cuatro de cinco folds externos.
Indicadores: no incorporar; HGB conserva el control y sus predicciones
negativas requieren atención durante el refinamiento del entrenamiento.
El 73.51% (2514/3420) de observaciones exteriores tenía coincidencia
bibliográfica conocida bajo la auditoría anterior. 675 sin coincidencia
conocida, 231 sin referencia conocida. No equivale a fuga demostrada.
Los nueve extremos pertenecen a un fold que carece de esos extremos
en TRAIN; no se elimina ninguno. Recuperación química cerrada sin
incorporación. El linaje de ensamblaje histórico sigue sin certificarse.

## 2. Consolidación bibliográfica (sin ajustes)

La nueva ruta verifica el checkpoint de preparación revisado y los 120
contratos, el manifiesto anterior y los nueve SHA256 exactos. Comprueba
cada identidad algoritmo/brazo/fold/observación, etiqueta, grupo y fuente
contra el snapshot. Si falta evidencia, bloquear: nunca repetir los
240 ajustes para reconstruirla automáticamente.

Consolidar referencias del combinado y las propuestas laterales
revisadas. Las 2734 correspondencias son propuestas de identidad,
no 2734 estudios. Normalizar Unicode, mayúsculas/minúsculas, espacios,
DOI y los identificadores GEOROC explícitos. No inventar DOI, no
unificar por semejanza de autor/año, no certificar referencias.
Los IDs con textos incompatibles se marcan ambiguos y no se
fusionan con aliases de texto. Se mantienen como señales conservadoras
de posible coincidencia. Registrar las referencias sin resolver y
las identidades no certificadas. No son predictores.

Sensibilidad: para cada fold exterior congelado, purgar de TRAIN las
filas con alguna coincidencia bibliográfica conocida con TEST. No
cambiar TEST, añadir datos ni consultar sus etiquetas para decidir
viabilidad. Los desconocidos permanecen, con conteos explícitos;
no presentar esta prueba como independencia certificada.
Umbrales fijados antes de ejecutar: retener al menos el 25% de TRAIN
y al menos 500 filas, 30 grupos espaciales y 20 observaciones TRAIN
superiores a 40 ppm. Si no cumple, no ajustar ese fold. Registrar
distribución por fuente antes/después y motivos de bloqueo. El efecto
observado combina reducción de TRAIN, cambio de composición y menor
coincidencia conocida; no atribuir causalmente toda diferencia a
dependencia bibliográfica.

## 3. Presupuesto experimental fijo

| Experimento | Nuevos ajustes máximos |
|---|---:|
| RF: ILR sin categorías | 30 |
| SVM: control e ILR | 60 |
| RF: control e ILR, TRAIN purgado por publicación, TEST idéntico | 10 |
| Total | 100 |

90 ajustes espaciales, más dos por fold bibliográfico viable (0–10).
No repetir los 240 ajustes verificados. RF conserva hiperparámetros
y semilla del control: 350 árboles, max_features=1, min_samples_leaf=1,
min_samples_split=2, bootstrap=True y semilla 42+10*fold+inner.
SVM RBF fijo: C=10, epsilon=.1, gamma=scale, escalado e imputación
dentro del pipeline TRAIN-only. No Optuna ni nuevas campañas.
Combinación: aplicar el contrato ILR a los diez óxidos y retirar las
cinco categorías (27 variables esperadas); preservar las derivadas,
la misma cohorte y particiones. Ajustar parámetros del contrato
solo sobre TRAIN. Para la sensibilidad bibliográfica volver a ajustar
el contrato dentro del TRAIN purgado; no reutilizar un transformador
ajustado con las filas eliminadas. Exportar hashes de matrices y
contratos de cada fit. Ningún modelo persistido.

## 4. Decisión y validación

Comparación pareada sobre identidades y etiquetas exactas. Reutilizar
RF control/sin categorías/ILR, conservar indicadores y HGB históricos
como evidencia descriptiva. Evaluar la nueva combinación junto con
los tratamientos RF vigentes. SVM compara sus dos brazos nuevos.
Selección por fold exterior usando solamente predicciones interiores:
RMSE estrictamente menor, MAE no mayor, cero predicciones negativas,
RMSE de cola >40 y magnitud del sesgo de cola no mayores al control.
Desempate fijo. Las predicciones exteriores son descriptivas y no
participan en la selección interior. Para recomendar revisión de
integración exigir además que el brazo pase las guardas exteriores,
las interiores en al menos 3/5 folds y mejore RMSE exterior en al
menos 3/5 folds. Estas condiciones adicionales son una pantalla
conservadora predeclarada; no relajar las guardas anteriores.
Resultados bibliográficos se comparan con controles de TRAIN completo
y control purgado en los mismos TEST viables. Si no hay folds viables,
registrar la limitación; no fabricar métricas ni consumir presupuesto.

Las recomendaciones no son aprobaciones productivas. Cualquier ajuste
fallido deja la ejecución parcial y no emite recomendaciones finales.
Solo después de revisar resultados se decide qué contrato, si alguno,
merece integración por familia. La integración en entrenamiento e
inferencia (persistencia, paridad, pruebas) depende de esa decisión.
Si ninguno pasa, conservar la representación canónica y documentar
el rechazo. No iniciar 4B ni optimizar entrenamiento en esta etapa.

## 5. Ejecución y evidencias

Tras git pull --ff-only, ejecutar 5 > 3 > 3 > 1. No repetir EDA,
preparación ni evaluación anterior. La opción M1 utiliza el cierre
vigente; M2 conserva su ruta. Una ejecución completa compatible se
reutiliza por identidad científica y hashes; una parcial no se
certifica ni se reutiliza como completa.

Directorio results/model_1/final_data_closure/closure_*/:
- manifest.json y data_closure.json (decisiones pendientes).
- publication_catalog.csv, publication_membership.csv.
- publication_purge_plan.csv, publication_purge_membership.csv.
- new_fits.csv, new_predictions.csv.
- inner_selection.csv, outer_predictions.csv, summary.csv, segments.csv.
- treatment_decisions.csv, publication_sensitivity.csv.

Entregar la consola, treatment_verification_*.json de
results/scientific_simulations/ y la carpeta de evidencias completa.
Las pruebas focalizadas cubren contratos combinados, presupuesto,
purga, aliases, guardas y selección interior; ejecutar además la
validación integral 5 > 3 > 1. No se ejecutaron aquí contra datos
locales ni se certificó una mejora predictiva. La fase arquitectónica
final y el cierre científico definitivo siguen pendientes de resultados.


## 6. Resultados locales verificados — 28/11/2026

Ejecución `closure_20261128T134024_875554Z_1299b8ff`, manifiesto
SHA256 `31ebe1d061e702f8c7b1d97409c00e4f6c9cb267981f44d24944109759f69bc9`.
Firma `76924383a5e11fd3675c9dc0e33ef4dc0dce5f6f65509f8cc93539387a4aef23`.
ZIP íntegro, 13/13 hashes coincidentes, 100/100 ajustes nuevos correctos,
240 ajustes anteriores reutilizados. Se verificaron 58.140 predicciones
nuevas, 44.460 exteriores consolidadas (incluidas las selecciones
interiores) y ausencia de claves duplicadas en ambos conjuntos.
RMSE, MAE y sesgo recalculados desde predicciones coinciden con
los ajustes exportados dentro del error de redondeo; RMSE y MAE
consolidados también coinciden. No equivale a repetir el entrenamiento.

| Brazo | RMSE global | R² | MAE | Guardas interiores | Victorias exteriores RMSE | Guardas exteriores |
|---|---:|---:|---:|---:|---:|---|
| RF control | 141.510029 | .249950 | 15.900032 | referencia | referencia | referencia |
| RF sin categorías | 141.115685 | .254125 | 15.844923 | 1/5 | 4/5 | no |
| RF ILR | 140.338706 | .262316 | 15.689388 | 0/5 | 3/5 | no |
| RF ILR sin categorías | 140.225753 | .263503 | 15.727552 | 0/5 | 3/5 | sí |
| SVM control | 161.996907 | .017055 | 17.142175 | referencia | referencia | referencia |
| SVM ILR | 162.197661 | .014618 | 17.400265 | 0/5 | 1/5 | no |

La combinación RF ILR sin categorías mejora descriptivamente RMSE
0.91%, pero falla MAE y magnitud de sesgo de cola en los cinco folds
interiores. No se selecciona por TEST. La selección interior final
RF conserva referencia en cuatro folds y sin categorías en el tercero;
SVM conserva referencia en todos. Ningún brazo nuevo cumple el criterio
de integración. Mantener los 33 predictores canónicos; no incorporar
ILR, ablación, indicadores ni combinación en producción.

### Sensibilidad bibliográfica

110 IDs GEOROC recuperados, 221 registros de aliases adicionales en
catálogo (331 registros, no publicaciones distintas). 2513/3420 filas
canónicas con propuesta recuperada, 3189 con alguna referencia, 231
desconocidas. Cero IDs marcados conflictivos en esta consolidación;
las identidades siguen sin certificarse. Se excluyen coincidencias
conocidas solo de TRAIN, sin cambiar TEST ni los folds originales.
5/5 folds viables, 5550 de 13680 membresías TRAIN retenidas (40.57%);
8130 eliminadas (59.43%). No queda coincidencia conocida en las
membresías retenidas; 924 membresías TRAIN retenidas carecen de
referencia. Los conteos de membresías no son muestras únicas.

| Fold | TRAIN retenido / 2736 | Grupos | Cola TRAIN >40 | RF completo | RF purgado | ILR completo | ILR purgado |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1101 | 91 | 121 | 19.9686 | 35.2833 | 17.5288 | 63.0321 |
| 2 | 997 | 94 | 119 | 17.3677 | 47.9052 | 17.8677 | 45.8177 |
| 3 | 1153 | 97 | 67 | 59.9408 | 75.4584 | 56.7508 | 98.5924 |
| 4 | 1074 | 86 | 119 | 14.0654 | 22.5609 | 14.5822 | 61.6855 |
| 5 | 1225 | 94 | 68 | 309.2480 | 339.1985 | 307.2702 | 337.7145 |

RMSE global RF purgado 157.986325 frente a 141.510029 completo;
ILR purgado 163.492491 frente a 140.338706 completo. El purgado
aumenta error en todos los folds para ambos brazos. ILR supera
al control purgado solo en folds 2 y 5. La sensibilidad combina
reducción de volumen, cambios de composición y coincidencia conocida;
no permite atribución causal a fuga, ni certifica independencia.
La representación canónica y los folds originales se mantienen.
El resultado limita las afirmaciones de generalización a publicaciones
no observadas.

### Cierre experimental y transición

Se da por revisada la campaña de datos: 340 ajustes entre evaluación
integral y cierre, sin nuevas muestras ni tratamientos admitidos.
No se requiere integración de nuevos transformadores. Las decisiones
de procedencia y fuentes permanecen vigentes; no se certifica el
linaje histórico ni un holdout independiente. Los resultados locales
son verificables, pero la suite integral de software posterior a
las últimas modificaciones sigue pendiente. Ejecutar 5 > 3 > 1 para
comprobarla; no repetir 5 > 3 > 3 > 1. Revisar compatibilidad de la
recuperación espacial 4B con la cohorte y el contrato congelados antes
de reanudar la optimización del entrenamiento. No se autoriza promoción,
cambio productivo, entrenamiento automático ni modificación de M2.

## 7. Validación del software posterior al cierre

Ejecución local `20261128T134658Z_0a32faa25b9846d48e6a50237ae8b5d6`, commit `94be1f5c89a7ecd677d40d9beba065c3c88742eb`, 28/11/2026. Fuente: consola proporcionada por el usuario; los archivos exportados no fueron inspeccionados independientemente.

- 1327 casos: 1324 aprobados, 0 fallos, 0 errores, 3 omitidos.
- 301/301 módulos, 0 deseleccionados, 8/8 comprobaciones correctas, Git limpio.
- Pytest 0; validación global 10 (incompleta por omisiones). Duración 07:34, cobertura 57.48%.
- Omisiones: dos por artefactos históricos locales no disponibles y una por extensión provisional M2 de 783 muestras no versionada. No se cuentan como aprobaciones.
- Criterios asociados: M1 27/27, M2 29/30, ARQ 105/109. Total 161/166.
- Respecto a la ejecución anterior, +12 casos y aprobaciones netas, +1 módulo, mismas omisiones por motivo y -0.07 puntos porcentuales de cobertura. La identidad de cada caso no se contrastó sin JUnit.

Cierre experimental de datos confirmado; validación de software ejecutada sin fallos detectados, con reserva de las tres omisiones. No repetir las campañas de datos. Siguiente acción: revisar compatibilidad de la recuperación espacial 4B con el contrato canónico y las evidencias históricas antes de autorizar su ejecución. No implica certificación integral de software, promoción ni cambio productivo.

## Transición a 4B

La revisión del código de recuperación espacial concluye que la representación de 33 predictores se conserva. Se implementó un preflight de compatibilidad de snapshot/folds y la guarda adicional frente a RF reciente, sin reabrir tratamientos. Ver [protocolo actualizado](M1_RECUPERACION_ESPACIAL.md). Comprobación local y diez ajustes diagnósticos pendientes.
