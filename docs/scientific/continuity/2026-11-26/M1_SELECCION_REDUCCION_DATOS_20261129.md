# M1 — decisión aprobada: selección y reducción de datos

Fecha: 29/11/2026 (Chile). Rama: feat/m1-fine-tuning. Base de revisión: d424a1b. Estado: **implementación del ajuste aprobada y publicada; pruebas locales y entrenamiento pendientes**. Esta decisión sustituye la prioridad de expansión B08 de los registros previos; sus evidencias siguen siendo históricas.

## Evidencia y diagnóstico

- Memoria OASIS, §§7.3.3–7.3.4 y 7.5: 2635 registros iniciales, 787 con Li válido, 681 finales; recorte Q2.5–Q97.5 del objetivo y SUM(no water) 94–102; KFold aleatorio anidado 5×5. RF: RMSE medio 5.361 ppm, R² medio .499. No se dispone de datos/splits originales suficientes para replicación exacta. El recorte previo restringe la población evaluada; la partición aleatoria puede compartir dependencias geológicas. No calificar fuga comprobada ni atribuir toda la brecha a estas diferencias. Fuente documental interna, no bibliografía pública del proyecto.
- LithiumScope: histórico interno 1120 muestras, máximo 597.1 ppm; ampliado 3420, 2744 GEOROC y 676 Mamani09, mediana 15, Q75 21.6, Q95 44, Q99 240, máximo 4160 ppm. La heterogeneidad y la cola hacen que cantidad no equivalga a información.
- B07: 9/9 extremos Macusani y 47/48 del grupo del fold 3 fuera del soporte químico TRAIN. B11: 40/40 fits verificados; RF A RMSE OOF global 75.353906, R² .787320, MAE 12.508429; RF C RMSE 75.522281, D 80.597004. Dos grupos (25+48 filas, no 73 errores individuales seleccionados) concentran 94.89% SSE; 89 filas Li>=100 concentran 92.50%. Macusani [30009] repartido entre folds 4/5; independencia por depósito no certificada.
- Campaña académica anterior (3263 filas): HGB combinado RMSE medio 7.074911, R² .631231, MAE 3.892598; 130 predictores frente a 33 reducen RMSE 2.28% respecto al canónico. Objetivo R² superado numéricamente, RMSE no; reducción requerida ~24.2% respecto de 7.074911. No comparar métricas globales espaciales con promedios académicos ni declarar superioridad entre poblaciones distintas.

Fuentes internas: [B07](M1_FASE6_DIAGNOSTICO_QUIMICO_B07_20261129.md), [B11](M1_AUDITORIA_CICLO_DATOS_B11_20261129.md), [expansión y campaña académica](M1_EXPANSION.md), comparación histórica de la biblioteca y memoria original.

## Cierre de adquisición ratificado

La búsqueda y ampliación ya se cerraron el 26/11: [catálogo y cierre](M1_FUENTES_Y_CIERRE.md), [resultados verificados](M1_CIERRE_DATOS_RESULTADOS.md) y [augmentación](M1_AUGMENTATION.md). Se agotó la línea de adquisición útil investigada para este proyecto (no una afirmación de inexistencia universal de datos). La política C2 mejoró RMSE medio de 7.074911 a 7.053262 ppm (~0.31%), empeoró RMSE de cola de 24.888575 a 25.093647 ppm y no superó las guardas; cero filas nuevas aprobadas. La reapertura posterior con McDermitt, Dutt y Leinster queda rechazada como línea de trabajo vigente, no simplemente pausada. Sus archivos y resultados se conservan como historial; no completar descarga, mapeo, licencias ni admisión como pendientes. Esto no implica que cada archivo no inspeccionado haya sido demostrado incompatible. La reducción usa los datos ya disponibles; no depende de nuevas adquisiciones.

## Alcance definitivo aprobado

Objetivo: reproducir el alcance predictivo de OASIS con una base mayor y cerrar M1. No desarrollar otro entrenador ni reorganizar arquitectura, menús o modelos. No ampliar fuentes ni repetir EDA.

Antecedentes recuperados: [PLAN_CIERRE.md](PLAN_CIERRE.md) fijó 2043 observaciones reales equivalentes como referencia; [RESULTADOS.md](RESULTADOS.md) documentó RF balanceado 2700 con RMSE medio 81.431717 vs 82.310168 del RF guardado en el dominio anterior. No son tamaños literales de TRAIN por fold ni garantía de mejora actual. La cohorte académica anterior de 3263 ya aplicaba el recorte previo al QC; el flujo ordinario no lo aplicaba.

| Componente | Cambio efectivo |
|---|---|
| Preparación | P2.5–P97.5 calculados sobre Li válido antes de QC 94–102, recorte inclusivo; exclusión de duplicados exactos con identidad conocida. Registro por fila, originales y preparación histórica no alterados. |
| Fuentes y química | Fuente combinada canónica local, sin descarga ni regeneración. Mantener 33 predictores y reglas QC originales; overlays B11 de investigación no se admiten automáticamente. No eliminar depósitos completos por residuales. |
| Selección | A recorte solo; B 2700; C 2400. Equivalentes de población completa, no cuotas de TRAIN. Estratos por fuente/grupo espacial/litología/banda Li y calidad de predictores. Reducción real únicamente dentro de TRAIN; si el cap no permite un representante por estrato se conserva el mínimo compatible y se informa el número efectivo. 2043 es referencia, no mínimo obligatorio. |
| Última evaluación | 30 fits RF/HGB (3 tratamientos × 2 familias × 5 folds), parámetros fijos, mismos TEST, selección por RMSE medio de ambas familias y desempates MAE/R². Se reutiliza resultado compatible; no repetir campañas anteriores. |
| Entrenamiento | Competencia existente de seis familias y Optuna, CV académico aleatorio 5×5, perfil no negativo sin sobremuestreo. La selección se aplica a cada TRAIN interno/externo y al fit final. TabNet utiliza grupos espaciales dentro de TRAIN para early stopping. |
| Criterios | Beneficio sobre baselines y evidencia completa; preferir candidato que cumpla ambos objetivos RMSE medio ≤5.361 ppm y R² medio ≥.499, después menor RMSE/MAE y mayor R². Se guarda candidato de desarrollo aunque no cumpla metas absolutas, sin activar. Guardas antiguas de dominio completo/extremos >696 no bloquean esta población. |
| Validación espacial | Cinco fits de la familia ganadora con parámetros fijados académicamente. Si la referencia archivada está disponible e íntegra, restringir sus folds y predicciones a las mismas identidades/verdades/grupos; si no, registrar la limitación y usar GroupKFold sin comparación pareada. |
| Fine-tuning | Condicionado a resultados. No ejecutar fase 6 antigua ligada a las 3420 filas; solo adaptar el ajuste especializado al nuevo contrato si hace falta. El entrenamiento ordinario ya usa Optuna. |

La población restringida se define con el objetivo medido antes de particionar, como la memoria: las métricas describen ese dominio, no generalización universal. El cribado y la competencia reutilizan folds académicos de desarrollo; no constituyen evaluación independiente. La comparación espacial restringida posterior también es de desarrollo. No confundir ppm con porcentaje; falta la cohorte/folds originales OASIS para una comparación estrictamente equivalente.

## Implementación y evidencia

- `preparation/target_filtering.py`, `preparation/training_data.py`: recorte y deduplicación opt-in del flujo ordinario; audit conserva motivos e identidades.
- `training/preprocessing/row_selection.py`, `treatment_policy.py`: selector representativo común, reutilizado por balanceo histórico; perfil sin sobremuestreo.
- `training/optimization/optimizer.py`, `training/execution/cv_runner.py`, `outer_folds.py`: selección en todos los fits, métricas TRAIN reales y registro de filas retenidas/excluidas por fold.
- `training/execution/reduced_protocol.py`, `training/competition.py`, `winner_finalization.py`: cribado acotado, configuración efectiva, comparación espacial, selección final y guardado mediante persistencia existente. Configuración efectiva se guarda junto al candidato. No entrenador paralelo ni opción nueva.
- `config/model_1.yaml`: política nueva habilitada para la ruta ordinaria; perfil de preparación histórica y llamadas explícitas permanecen disponibles. La configuración histórica de fase 6 no es el contrato nuevo.
- `tests/scientific/treatments/test_m1_reduced_training.py`: percentiles, duplicados, alineación, reproducibilidad, aislamiento, estratos, perfil sin sobremuestreo y cribado/selección final con dobles de prueba.

Salida bajo `results/model_1/runs/<run_id>/`: `tables/stage_exclusions.csv`, `reduced_treatment_screen.csv`, `final_training_selection.csv`, `competition_ranking.csv`, OOF y evidencias por algoritmo, `reduced_spatial_folds.csv`, `reduced_spatial_oof.csv`; manifiestos `reduced_training.json`, `reduced_effective_config.yaml`, `reduced_final_selection.json`, `reduced_spatial_comparison.json`. Candidato ordinario bajo `models/model_1/trained/<run_id>/`, con contrato final, metadatos, hashes y verificación de serialización. La aplicabilidad se calcula sobre filas realmente ajustadas.

## Ejecución local

1. Actualizar rama y ejecutar pruebas focalizadas del tratamiento y regresión general del software.
2. Si no hay fallos nuevos, menú habitual **2 > 1 > 1** (Entrenar modelos > Entrenamiento > M1). El cribado, selección, competencia, comprobación espacial y guardado forman una ejecución. No repetir EDA ni usar el fine-tuning de fase 6 anterior.
3. Revisar ranking, metas, filas efectivas, estabilidad y artefacto. Si cumple, terminar M1; si no, decidir si basta un ajuste acotado sobre este contrato. No promover ni publicar sin autorización.

No se han ejecutado fits ni pruebas completas contra el checkout Windows en esta intervención. No declarar métricas mejores ni modelo generado hasta disponer de resultados locales.

## Fuentes descargadas: estado al cierre

- McDermitt: consola del usuario muestra XLSX y DOCX descargados e inspeccionados, no mapeados; cero filas aprobadas.
- Dutt: usuario informa descarga de all_dataset_4498.tar.gz. El intake no admite .tar.gz ni subdirectorios; extracción del XLS de roca total no requerida: B08 cerrado y reapertura rechazada. Ubicación final y contenido no verificados.
- Leinster: PDF del artículo (no tabla S1); suplemento enlazado devuelve 404 según captura del usuario. No insistir en obtenerlo. Mantener referencia, sin admitir datos.
- Intake d424a1b: 8/8 pruebas focalizadas aprobadas según consola. No ejecutar más intake ni solicitar evidencias de estas fuentes. No son pendientes ni bloqueantes de M1.

## Pendientes vigentes

B07 reutilizar diagnóstico; B08 cerrado; reapertura rechazada; B09 implementación publicada, validación local pendiente; B10 competencia ordinaria autorizada después de pruebas; B11 evidencia existente reutilizada, no reabrir campañas; fase 7 revisión de candidato. M2 congelado. No workflows, merge ni release. Mantener el historial y los resultados negativos.


## 30/11 — entrenamiento ordinario completado

Registro run.json recibido del usuario: training_20261130_072318_m0300_4f385550, commit b713af8588837846e3d77631de12029e8dc5c589, estado completed, seis algoritmos completos, preflight pass. Duración 3 h 29 min 8 s. Fuente SHA-256 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94. Firma d3b6e8090cdab78591e5ce52a21b0874536d18882ae843308b447f490c08b7ab. Li válido 3692 → recorte 3506 → QC 3263; 33 predictores, 242 grupos candidatos, KFold aleatorio. Límites 4.2439–126.12 ppm.

| Tratamiento | RMSE medio | MAE medio | R² medio |
|---|---:|---:|---:|
| trim_only (seleccionado) | 7.640488 | 4.236722 | .569997 |
| balanced_2700 | 7.699910 | 4.315160 | .562659 |
| balanced_2400 | 7.776401 | 4.403243 | .554210 |

30/30 fits. No forzar submuestreo adicional con la política probada. Ganador XGBoost identity, RMSE medio 7.207924, MAE medio 3.997195, R² medio .617979; global RMSE 7.237998, MAE 3.997075, R² .617356, bias .071140 ppm, mediana AE 2.184965, P90 AE 9.299003. HGB 7.478524/.586929, CatBoost 7.771564/.557636, RF 7.788055/.553559, SVM 8.611705/.454586, TabNet 9.956714/.264375 (RMSE/R² medios). Baselines media/mediana: 11.663924/11.981233 RMSE medios.

OASIS 5.361/.499: se supera R², no RMSE. El RMSE está 34.45% sobre la referencia y requiere bajar 25.62% respecto al candidato. Frente al mejor HGB histórico combinado 7.074911/.631231, no hay mejora numérica (RMSE +1.88%); frente al HGB fase 6 7.593259/.574827, mejora descriptiva. No confundir con superioridad espacial o independiente. El candidato se guardó según run.json; release_gate_pass=false, activo intacto. Falta revisar reduced_spatial_comparison.json, ranking, OOF, final_training_selection.csv y contrato/integridad del candidato para decidir ajuste acotado XGBoost/HGB. No repetir EDA, tratamiento ni adquisición; no iniciar otra campaña ni promover por este registro.

Validación del software en b713af8 aportada previamente: 1661 casos, 1657 aprobados, 4 omitidos, 0 fallos/errores, 59.47% cobertura; 9/9 comprobaciones; certificación formal incompleta por Git. No equivale a validar los cambios de exportación o configuración posteriores.
