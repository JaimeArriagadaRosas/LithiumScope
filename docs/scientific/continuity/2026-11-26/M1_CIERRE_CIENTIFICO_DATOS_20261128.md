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
