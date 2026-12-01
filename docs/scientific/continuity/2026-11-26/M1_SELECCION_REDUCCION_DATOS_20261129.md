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


## 30/11 — revisión de evidencias y ajuste final aprobado

ZIP Evidencias(20261130-151141).zip: 53 archivos (47 CSV, 6 JSON; 15 ≤2 KiB). Falta high_lithium_residuals_catboost__identity.csv; causa no confirmada. Los 47 CSV son legibles con múltiples columnas; Excel regional puede abrirlos como una sola columna. El ZIP no contiene XLSX. numeric_correlations.csv tiene índice anónimo; se etiqueta variable.

Resultados espaciales pareados sobre 3263 observaciones: XGBoost global RMSE 9.096793, MAE 5.463358, R² .395586 frente a release 10.030804, 5.995299, .265098. Mejora RMSE 9.31%; mejora en los cinco folds. Comparación de desarrollo restringida, no holdout. XGB académico TRAIN RMSE medio 1.339859 vs TEST 7.207924; 135 observaciones >40 ppm (4.14%) concentran 51.37% de SSE. El resto RMSE global 5.155462; no se eliminan las colas para mejorar métricas.

Decisión aprobada: prioridad RMSE medio ≤5.361 y R² medio ≥.499; referencia release espacial complementaria. Fine-tuning ordinario existente 2 > 2 > 1 dirige a candidato XGBoost y HGB, no campaña histórica. Misma fuente, 3263 muestras, 33 predictores, mismo recorte trim_only, mismos cinco folds; sin cribado nuevo, adquisición, EDA ni robustez sintética adicional. SHA-256 de las tablas entregadas fijados en config/models/model_1/fine_tuning.yaml. Parámetros recuperados de checkpoints sellados de cada fold y verificados contra OOF; parámetros de cohorte completa solo en búsqueda final. Rangos locales (radio 35%, factor log 3), XGB añade min_child_weight, gamma, reg_alpha, reg_lambda; HGB mantiene espacio original acotado. 32 y 20 intentos respectivamente por cada optimización exterior/final; hasta 1560 fits internos, 10 exteriores, 5 espaciales y fit final. Los TEST externos son de desarrollo ya estudiado. No hay garantía de superar las metas. Persistencia existente, comparación con candidato y por banda, no promoción automática. No ejecutar si las pruebas locales o preflight fallan.

Exportación: consolidar diagnósticos high_lithium_confusion, high_lithium_residuals y robustness en tres CSV con identidad de variante; preprocessing.json único por variantes; conservar folds y OOF individuales para consumidores científicos y centros. Evitar duplicación de ranking, pipeline, descriptivos, correlaciones, baselines, folds, predicciones y robustez en hojas de model_1_results.xlsx; incorporar complementos restantes en el mismo libro. No modificar los 53 originales. No borrar checkpoints ni DB de Optuna hasta inventario de dependencias; el archivo bloqueado no se toca. Los archivos históricos necesarios para el ajuste se verifican al iniciar. Legacy de configuración no existe; legacy_simulations.py no se ha retirado por falta de inventario exhaustivo de consumidores.

Implementación y pruebas focalizadas publicadas; pendiente ejecutar localmente. No se ejecutaron fits ni se cambió modelo activo, M2, main, releases o workflows.


## 01/12 — refinamiento completado y ponderación final aprobada

Run control training_20261201_095422_m0300_36870da5, commit f030f569, completed, duración 50m35s, preflight pass, sin fallos y sin cribado repetido. XGB RMSE/MAE/R² medios 7.1174808208 / 3.9650120296 / .6267953557 frente a 7.2079240372 / 3.9971952910 / .6179791434 ordinario; RMSE global 7.1380362762. HGB 7.506493/.583974 no prioritario. Espacial restringido global: control 9.2334494732 / 5.5004434433 / .3772901731, ordinario 9.096793 / 5.463358 / .395586, release 10.0308044528 / 5.9952993631 / .2650982299. Mejora sobre release, pero retroceso espacial respecto al ordinario. 135 filas >40 ppm siguen aportando aproximadamente la mitad de SSE. Objetivo académico RMSE 5.361 pendiente, R² .499 superado; no hay holdout independiente.

Último ajuste por menú 2 > 2 > 1: A es el control refinado, reutilizado sin fits; B pondera TRAIN >40 ppm con razones 1.5, 2 y 3; C usa frecuencia TRAIN por bandas ≤10, 10–20, 20–40, 40–60, 60–80, 80–100 y >100 ppm con exponentes .25, .50, .75 y razón máxima 4. Pesos positivos normalizados a media 1. Sin copiar/retirar filas, sin alterar predictores ni particiones, sin HGB. Todos los hiperparámetros XGB del fold previo congelados; los de cohorte completa solo para optimización final. Tres intensidades exhaustivas por brazo, cinco folds externos × cinco internos más búsqueda final: 180 fits internos, 10 exteriores, cinco espaciales y un fit final de ganador experimental. Grid sin poda; no seleccionar por TEST interno contaminado ni usar TEST externo para estimar pesos. Misma preparación obligatoria para comprobar identidad. SHA-256 de run.json, comparación espacial y ambas tablas entregadas fijados en fine_tuning.yaml; OOF cotejado con checkpoints sellados y métricas revisadas. Los 30 ajustes de cribado originales permanecen referenciados, no se repiten.

Se añade weighting_comparison.csv al libro existente con las tres estrategias, RMSE/MAE/R², RMSE y sesgo de cola y RMSE del cuerpo. Si el ponderado no mejora al control, conservar el control como preferencia académica; el ganador de los dos brazos ponderados se guarda como candidato experimental sin activar ni promover. Comparación espacial adicional del ganador con control y release; la meta académica tiene prioridad. No se ejecutó entrenamiento ni se certificó localmente. Empaquetado y M2 aplazados.

## 01/12 — ponderación cerrada y optimización dirigida al RMSE

Run training_20261201_114643_m0300_2b436a74 (5ddf8c3), completed, preflight pass, 8m49s, dos brazos sin fallos y cero fits de cribado. Moderada: RMSE/MAE/R² medios 7.177039/4.002485/.621318; adaptativa 7.259386/4.036800/.612633. Ninguna supera al control refinado 7.117481/3.965012/.626795. Moderada mejora ligeramente RMSE de cola (24.678850 vs 24.784114 ppm), pero deteriora el cuerpo (5.281108 vs 5.161425 ppm). Espacial moderada 9.133283/.390727 frente a control 9.233449/.377290 y release 10.030804/.265098. Conservar control como preferencia académica y ordinario como mejor RMSE espacial observado. No activar el ganador experimental; release_gate_pass=false.

Nuevo estudio autorizado: diagnóstico descriptivo del OOF del control por fuente, grupo, fold, concentración, presencia/ausencia de características, cuartiles/categorías, correlación de rangos con error absoluto y 50 mayores residuos. No usar ese diagnóstico para seleccionar características, eliminar filas o ajustar pesos. Se conserva la identidad de la población, 3263 filas/33 predictores, trim_only, semillas y particiones; no adquisición, EDA ni nuevo cribado. Se sellan hashes de los tres archivos recibidos del experimento negativo y se reutilizan los checkpoints verificados del control.

Cinco brazos XGBoost: cuadrático en ppm con reoptimización, cuadrático con raíz y con log1p (inversión no negativa, sin tope superior), Gamma y Tweedie (potencia 1.1–1.9). Funciones alternativas no garantizan reducir error de cola; todas se seleccionan por RMSE en ppm tras inversión, exclusivamente en folds internos. 16 intentos por brazo y optimización, sin poda: hasta 2400 fits internos (5 brazos × 6 optimizaciones × 16 intentos × 5 folds), 25 externos, 5 espaciales y 1 final. Hiperparámetros básicos con radios del control de cada fold; regularización reabierta para distintas escalas. Parámetros de cohorte completa solo para optimización final. No repetir la ponderación. La comparación académica mantiene el control como preferencia si ningún brazo válido mejora RMSE preservando R² ≥ .499, o si la comparación es incompleta. El ganador experimental puede guardarse sin activar por el entrenador canónico. Evaluación espacial secundaria del ganador, no holdout independiente.

Salidas: rmse_control_residual_groups.csv, rmse_control_feature_errors.csv, rmse_control_worst_rows.csv, rmse_comparison.csv, además de evidencias canónicas de folds/OOF, comparación espacial y XLSX. Meta académica RMSE ≤5.361 ppm y R² ≥.499; no afirmar comparabilidad estricta con OASIS ni éxito sin resultados. Implementación en GitHub; ejecutar primero pruebas focalizadas y después menú 2 > 2 > 1. Sin acceso remoto, fits locales, promoción, merge, cambios a M2 ni empaquetado.

## 01/12 — cierre RMSE y corrección del dominio académico

Run training_20261201_120933_m0300_7f1b3cbd, commit a57b69e, completed (43m20s), 5/5 brazos válidos, sin mejora académica. Control RMSE/MAE/R² medios 7.117481/3.965012/.626795. Identidad 7.275407/4.012663/.610581, raíz 7.488502/4.056492/.587607, log 8.076298/4.326379/.521186, Gamma 7.976481/4.302012/.533121, Tweedie 7.583163/4.071780/.577701. Mejor desarrollo espacial observado: identidad 9.009008/5.323131/.407195 frente a release 10.030804/5.995299/.265098. Sin holdout independiente ni promoción. Se descarta especialización de cola en este ciclo.

Revisión directa de la memoria de referencia, §§7.3.3–7.3.4 (pp. 51–52), Fig. 5 (p.112), Fig. 9 (p.117): se excluyen extremos de Li (Q2.5–Q97.5) y balances de óxidos fuera de 94–102; los gráficos finales muestran aproximadamente 6–43 ppm, no límites exactos publicados. LithiumScope aplicó los mismos percentiles sobre una distribución diferente y conservó 4.2439–126.12 ppm. Las 135 filas >40 ppm (4.14% de 3263) explican aproximadamente mitad del SSE; RMSE OOF global del control <=40 ppm 5.161425. No equivale al RMSE medio por fold de referencia 5.361.

Usuario aprobó fijar ahora el dominio académico inclusivo 6–43 ppm, aproximación visual declarada, sin buscar cortes por rendimiento ni borrar datos originales. Intersección con la cohorte previamente verificada, conservando asignación de cada fila a su fold externo original; nuevas particiones internas solo en TRAIN restringido. Primero diagnóstico sin fits de control refinado y candidato identidad del último estudio, evaluados en exactamente las mismas filas retenidas, medias de RMSE/MAE/R² por fold y métricas globales por separado. Entrenar si se conservan al menos 681 filas, folds utilizables, RMSE medio del control restringido inferior al amplio y R² positivo. Un único XGBoost cuadrático no negativo, 16 trials por optimización, máximo 480 fits internos, 5 externos, 5 espaciales secundarios y 1 final. Centros por fold del control, sin competir con familias o pérdidas descartadas; no repetir cribado. Si no se cumple la guarda, publicar diagnóstico y detener sin ajustes. Comparar predicciones nuevas y previas sobre TEST común, incluyendo espacial de desarrollo, no afirmar equivalencia estricta ni generalización fuera del dominio. No promoción. Menú 2 > 2 > 1 temporal hasta consolidación integral del empaquetado final. Pruebas locales pendientes.

## 01/12 — cierre aprobado

Ejecución training_20261201_130918_m0300_c8ab98f4 completada, objetivos académicos satisfechos y mejora espacial pareada verificada. Se designa el XGBoost de dominio 6–43 ppm como candidato definitivo para próximo release, no activado. Consultar [cierre científico y tablas completas](M1_CIERRE_CIENTIFICO_20261201.md). No repetir experimentos; la consolidación del flujo integral y validación de publicación quedan pendientes.
