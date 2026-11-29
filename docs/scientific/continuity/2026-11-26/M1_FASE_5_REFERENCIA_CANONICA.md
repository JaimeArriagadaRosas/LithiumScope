# M1 — fase 5: candidato de referencia canónico (28/11/2026)

Aprobación del usuario: cerrar 4B, consolidar metodologías, auditar familias, integrar únicamente mejoras elegibles al flujo habitual y ejecutar finalmente entrenamiento M1 desde el menú. No autoriza promoción, merge ni modificación de datos o M2.

## 5.1. Cierre y consolidación

4B completa, sin candidato integrado elegible. Mantener 3420 filas, 244 grupos, 33 predictores, SHA256 del combinado 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94. Conservar los folds espaciales congelados. 3263 filas académicas, protocolo separado. No reabrir los 340 ajustes del cierre de datos ni las campañas de pérdida, stacking, síntesis o recuperación.

| Componente | Disposición |
|---|---|
| Preparación estable, paridad sin Li, CV espacial anidada, trazas, evidencia y recursos | Conservar y verificar en el flujo ordinario |
| 33 predictores canónicos; RF squared error, HGB squared error, CatBoost RMSE | Controles/familias admisibles; no congelar ganador por TEST |
| ILR, ablación categórica, indicadores y combinación | No integrar: cierre de datos rechazó nuevas transformaciones |
| Nuevas muestras, expansión D4, transferencia H/I, síntesis | No incorporar: cero nuevas filas aprobadas |
| HGB/Ridge y fallback 4B | Evidencia experimental; guarda espacial fallida, no integrar como candidato |
| Políticas de pérdida alternativas, correcciones y mezclas sin guardas | No añadir al entrenamiento por resultados descriptivos |
| Tratamientos históricos ya integrados en refinement_v1 | Auditar alcance y compatibilidad; no confundir con nuevas extensiones. Cualquier restricción del perfil exige configuración versionada y pruebas. |

## 5.2. Auditoría comparativa inicial de familias

Fuentes: RESULTADOS.md, M1_EXPANSION.md, M1_AUDITORIA_ENTRENAMIENTO.md, M1_CIERRE_CIENTIFICO_DATOS_20261128.md, M1_RECUPERACION_ESPACIAL.md. Comparación descriptiva de TEST espacial reutilizado; no selección interna nueva.

| Brazo | RMSE global ppm | RMSE medio | MAE global | R² global | Disposición |
|---|---:|---:|---:|---:|---|
| SVM release |159.846300|87.448705|16.320391|.042980|Referencia publicada |
| RF histórico guardado |152.302214|82.310168|15.303595|.131184|Conservar como candidato anterior |
| RF reciente canónico (350 árboles) |141.510029|84.118111|15.900032|.249950|Control reciente, no modelo persistido por cierre |
| RF fijo 4B (500 árboles) |141.744032|83.977091|15.848573|.247468|Control diagnóstico |
| HGB canónico |150.269621|109.262477|17.969185|.154219|Control; no afirmar mejora integral |
| Ridge con respaldo primario |138.786905|87.341437|16.910435|.278539|No elegible |
| CatBoost B histórico balanceado |144.328269|80.800935|16.079038|.219778|Diagnóstico; revisar contrato |
| CatBoost H (D4 peso .10) |111.579554|68.506516|14.910078|.533679|Mejor exploratorio espacial, no elegible |
| HGB H (D4 peso .10) |129.832405|74.593312|14.554447|.368633|Diagnóstico, no elegible |

CatBoost H empleó extensión experimental ponderada; no trasladar sus datos o política al conjunto congelado. IC95 agrupado de delta RMSE H-B [-59.994947, 8.432960]; no demuestra superioridad independiente. RF reciente mejora error global pero empeora RMSE medio y MAE frente al RF histórico: tampoco es ganador automático. El protocolo académico conserva HGB combinado 7.074911/.631231 como contraste histórico enriquecido; su entrada no es el contrato canónico y no alcanza RMSE OASIS 5.361. SVM, XGB y TabNet siguen siendo familias registradas, sin evidencia nueva que justifique excluirlas por TEST. No mezclar resultados académicos y espaciales para ordenar familias.

Inspección de código vigente: config/model_1.yaml registra seis familias, CV 5x5 espacial, semilla 42, sin fallback aleatorio, perfil refinement_v1, 20 trials salvo TabNet 8 y CatBoost 12; Optuna minimiza RMSE medio interno, con poda y checkpoints. factory.py construye pipeline por familia; RF y CatBoost disponibles con pérdidas canónicas. treatment_policy.py permite copias raras de TRAIN y transformaciones/ablaciones específicas; no utiliza automáticamente D4. No equivale al cierre experimental de datos. competition.winner_rule usa menor RMSE medio exterior, con development_gate respecto de baselines TRAIN. Se debe verificar selector, persistencia, activación y rutas de menú antes de intervenir: una victoria por RMSE no implica cumplir guardas contra referencias archivadas.

## 5.3. Diseño de selección y contrato de entrenamiento

No proclamar ganador a partir de la tabla histórica. Mantener RF como referencia de continuidad y CatBoost como familia competidora; conservar las restantes familias en la auditoría y justificar cualquier exclusión del flujo. Antes de entrenar, verificar que el menú 2 (Entrenar modelos) -> 1 (M1) usa el contrato congelado y no adquiere/reconstruye datos ni activa automáticamente el ganador. Reutilizar funciones canónicas y evidencias compatibles, no duplicar pipeline.

- Congelar la selección de metodología y el presupuesto antes de ejecución; documentar perfil y parámetros. No introducir tratamientos nuevos por métricas TEST.
- Auditar/ajustar selección exclusivamente con TRAIN interior. TEST exterior evalúa el procedimiento elegido, no decide parámetros o política por fold. Mantener protocolos separados.
- Conservar guardas del plan original: RMSE medio/global, MAE, cola >40, extremos >696, estabilidad y sesgo frente a controles pertinentes; explicitar cada comparación. Si no hay elegibilidad, documentar bloqueo; no relajar retrospectivamente.
- Revisar identidad/hash, particiones y paridad sin Li antes de fit. Ningún candidato reemplaza el release ni el RF anterior. Persistencia separada con identidad y manifiesto; probar carga y paridad, sin activar.
- Fase 6 se reserva para fine-tuning especializado después de una referencia reproducible; no repetir búsqueda histórica por defecto.

## 5.4. Ejecución local

Pendiente auditar código del selector, persistencia y menú, cerrar contrato, implementar ajustes necesarios y probarlos. Solo entonces ejecutar menú 2 -> 1 en el entorno del usuario. No hay comando nuevo autorizado para ejecutar ahora; no utilizar 1 (predicción). La aprobación del plan no es certificación de un candidato.

Estado: 5.1 cerrada, 5.2 auditoría documental/inspección inicial realizada, 5.3 pendiente revisión del flujo efectivo y congelación, 5.4 bloqueada hasta implementación/validación. Fases 6–7 pendientes. No se ha realizado ningún fit nuevo ni cambiado código productivo.


## Iteración 5.3A — auditoría del flujo y guarda de referencia

Ruta real confirmada en cli/menu.py y cli/train_command.py: **2 -> 1** (el README general estaba invertido). pipeline.py delega a require_model_1_dataset, que ya bloquea adquisición cuando la fuente combinada congelada está configurada y verificada. Preflight genera folds, competencia verifica OOF y winner_finalization exige baselines TRAIN y development_gate. save_model_bundle usa staging, no sobrescribe, comprueba paridad y guarda candidato experimental con activate=False. No duplicar estos mecanismos. Brechas: verificar el archivo 4B y partición congelada en el flujo ordinario, añadir guardas contra las cuatro referencias, impedir ajuste final si fallan, verificar perfil y exclusión de cualquier reserva. El protocolo de preparación compara configuración completa, por lo que no modificar config/model_1.yaml sin resolver explícitamente su compatibilidad.

Se agregan validation/reference_checkpoint.py y evaluation/reference_gate.py sin dependencia del paquete experiments, y tests/scientific/methodology/test_m1_phase5_reference_gate.py. Verificación del manifiesto 4B y siete hashes, fuente, esquema, protocolo de folds, identidad, grupo, verdad y predicción. La guarda reproduce RMSE medio/global estrictos, cola >40, extremos >696, MAE +.1 y no negatividad frente a SVM, RF histórico, HGB canónico y RF reciente. Mantener además las guardas existentes de estabilidad/sesgo TRAIN-only. Se reportan sesgo de cola y peor fold de cada referencia sin crear nuevos umbrales retrospectivos. No modifica el ranking ni convierte una evaluación de desarrollo en release. Los componentes todavía no están conectados a la competencia; la verificación de snapshot exacto y paridad de inferencia real antes del fit queda para el cableado. Pruebas nuevas escritas, aún no ejecutadas en el repositorio. No iniciar menú 2 -> 1 todavía.


## Iteración 5.3B/C — cableado de la competencia [sin ejecución de fits]

El menú 2 -> 1 selecciona exclusivamente el dataset local verificado y el contrato fase 5. Las llamadas explícitas con dataset conservan el API general para pruebas y otros estudios. Se verifica la evidencia 4B, su manifiesto de preparación y snapshot exacto (valores, esquema, fuentes, IDs, grupos, objetivo, elegibilidad) y la paridad de inferencia sin Li; no se repiten EDA ni tratamientos. Se comprueba el perfil histórico de entrenamiento contra la configuración EDA revisada. Se vincula la firma de entrenamiento a la referencia para no reusar una competencia antigua sin guarda. El gate opera después de los baselines y antes de construir/guardar el candidato final; exporta evidencia y nunca activa el modelo. El SVM histórico puede tener predicciones negativas (mínimo -6.501144); conservarlas sin alterar la referencia, exigir no negatividad a candidatos. El presupuesto histórico de Optuna permanece sin ampliación, con 100 trials agregados por conjunto de cinco folds internos por familia según configuración total; máximo 3000 evaluaciones internas incluyendo optimización final por familia (100 trials agregados × 5 folds × 6 ciclos). No introducir nuevos tratamientos ni eliminar familias a partir del TEST. La prueba académica separada y la verificación de recuperación/persistencia del candidato permanecen pendientes antes del cierre de fase 5. No GitHub Actions ni workflows en ramas de trabajo; validación local. No ejecutar todavía la competencia hasta confirmar preflight y pruebas focalizadas.


## Iteración 5.3D — validación local aprobada; autorización de ejecución espacial

Consola entregada por el usuario: git pull --ff-only desde 517b4e5 a dad0ef4. Ejecución `python -m pytest tests/scientific/methodology/test_m1_phase5_reference_gate.py tests/scientific/experiments/test_integral_spatial_recovery.py -q`: 18/18 (47.85 s), 0 fallos. `python -m lithiumscope.model_1.training.execution.reference_preflight`: fuente, snapshot, EDA, particiones, referencias y paridad verificados; 4765 filas crudas, 3692 tras validez, 3420 tras QC, 33 predictores, 244 grupos. Cero ajustes. Evidencia de consola, no suite integral ni reproducción independiente. Configuración no alterada.

Corrección de recuento de presupuesto de la sección anterior: los trials por familia suman 100 (RF/XGB/SVM/HGB 20 cada uno, TabNet 8, CatBoost 12). El máximo es 3000 evaluaciones de folds interiores **en total entre las seis familias** (100 trials x 5 folds internos x 6 ciclos de búsqueda, incluidos los cinco exteriores y la búsqueda de parámetros finales); poda/reanudación puede reducirlos. Se añaden 30 ajustes exteriores y hasta un ajuste final de candidato; TabNet puede realizar ajustes internos adicionales para parada y refit. No ampliar presupuesto ni repetir por defecto.

Ejecutar una vez `python main.py`, menú 2 -> 1. Entregar consola completa y carpeta del run indicada por la aplicación en results/model_1/runs/<run_id>. Si se guardó candidato, entregar metadatos JSON, feature_schema.json, final_fit_contract.json, artifact_integrity.json y candidate_status.json de models/model_1/trained/<run_id> (no enviar pesos joblib por defecto). Revisar ranking, OOF, manifiestos, estados, fallos y paridad serializada; si no hay elegibles, no reintentar ni relajar guardas. Si queda parcial con candidato, revisar antes de reanudar para no intentar sobrescribir el artefacto versionado. No activar candidato.

Protocolo académico: no evaluar los pesos ajustados sobre las 3420 filas en una subpoblación que ya vieron. Una vez identificado candidato espacial elegible, evaluar su familia/procedimiento por separado sobre la cohorte congelada 3263, KFold aleatorio 5, seed42, con selección de hiperparámetros exclusivamente dentro de TRAIN académico (sin reutilizar parámetros escogidos en los folds espaciales ni el fit final). Comparar RMSE medio y R² medio frente a 5.361/.499 y control HGB canónico 7.239729/.611629, cola y MAE; conservar la brecha y no presentar independencia. Congelar presupuesto y diseño específico antes de ejecutar ese contraste, sin reabrir campañas. La fase 5 no está cerrada por este preflight; falta evidencia de competencia, persistencia y contraste académico. Fase 6 sigue pendiente. Sin workflows en ramas de trabajo, sin promoción ni cambios en M2/datos/producción.

## Continuidad tras reorganización de almacenamiento

El registro de competencia en state.json identifica `training_20261128_113054_m0300_84bb154a` (parcial, seis familias evaluadas, cero elegibles, ganador relativo random_forest__identity). Se conserva como referencia de desarrollo junto al diagnóstico y los checkpoints; la recuperación de parámetros verificó 46 entradas localmente antes del push d76e6e9. No hay autorización para repetir el entrenamiento ni promocionar el ganador. El preflight vigente debe revalidar las rutas canónicas trasladadas sin cambiar identidades lógicas de manifiestos congelados. La opción 6 ahora protege las rutas originales y físicas y rechaza conflictos de hashes (7f3209f, 1796431); los dos nuevos casos de regresión requieren ejecución local. Tras validar software y mantenimiento, ejecutar únicamente preflight M1 desde 2 → 2 → 1, revisar evidencia completa y decidir autorización de campaña de fase 6 por separado. El diseño de fase 6 conserva los límites y guardas; no se certifica un candidato de fase 5 elegible ni se declara fase 7 cerrada. M2, producción y release sin cambios.
