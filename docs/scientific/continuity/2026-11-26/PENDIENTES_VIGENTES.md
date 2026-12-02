# Registro vigente de pendientes — 29/11/2026

Fuente operativa: [PLAN_CIERRE_INTEGRAL.md](PLAN_CIERRE_INTEGRAL.md) y state.json. Este registro resume los compromisos de las intervenciones recientes; no sustituye los criterios científicos ni la trazabilidad histórica de los 166 criterios. Actualizar estados y evidencia al cerrar cada elemento, sin confundir implementación con validación. No abrir nuevos menús, iniciar entrenamientos, modificar modelos activos, publicar releases, fusionar main ni activar workflows sin autorización correspondiente.

## Decisión vigente — selección y reducción M1 (29/11/2026)

El usuario aprobó implementar el ajuste definitivo de entrenamiento y documentar su alcance. Ver [plan de selección y reducción](M1_SELECCION_REDUCCION_DATOS_20261129.md). Se ratifica el cierre del 26/11 documentado en [fuentes](M1_FUENTES_Y_CIERRE.md) y [resultados](M1_CIERRE_DATOS_RESULTADOS.md): adquisición agotada operativamente, cero nuevas filas aprobadas y reapertura rechazada. Este bloque prevalece sobre instrucciones anteriores de ampliación, adquisición y repetición de campañas; las entradas inferiores se conservan como historial.

| ID | Estado vigente | Próxima acción |
|---|---|---|
| B07 | Evidencia reutilizable | Aplicar diagnóstico químico existente a la selección. |
| B08 | Cerrado; reapertura rechazada | No descargar ni incorporar nuevas fuentes. McDermitt inspeccionado, Dutt archivo comprimido informado, Leinster PDF sin tabla; 8/8 tests de intake según consola. Cero filas admitidas; no quedan pendientes de adquisición, descarga, mapeo o admisión. |
| B09 | Cribado completado | 30 ajustes; trim_only gana con RMSE 7.640488. Cohorte 3263; no forzar reducción 2700/2400. |
| B10 | Entrenamiento ordinario completado | XGBoost 7.207924 RMSE medio / .617979 R² medio; modelo guardado, gate false. |
| B11 | Correcciones verificadas reutilizables, no cerrado integralmente | Resolver solo dependencias necesarias, preservar políticas y paridad. |
| B06 / fase 7 | Pendiente de evaluar candidato | RMSE objetivo no alcanzado; revisar comparación espacial, OOF y parámetros antes de decidir ajuste acotado. |
| C01 / M2 | Congelado | Sin cambios. |

No se exige conservar 3420 muestras. Mantener originales y controles históricos; no seleccionar por errores de TEST ni confundir dominios académicos y espaciales. No workflows, merge, release ni modificación de fuentes originales. El entrenamiento local está autorizado después de validar el software.

## Condición de continuidad

Fase 6 M1 concluida; consola y Finetuning.zip recibidos. 480 intentos terminales, cero candidatos espaciales y cero candidatos académicos con ambos objetivos. Ver [cierre y continuidad aprobada](M1_FASE6_CIERRE_Y_CONTINUIDAD_20261129.md). Migración v2 completada y comprobada localmente; no iniciar otra campaña ni alterar evidencia sellada.

## Pendientes aprobados, por condición de desbloqueo

| ID | Trabajo | Estado | Condición de desbloqueo / criterio de cierre |
|---|---|---|---|
| A01 | Consola compacta de fine-tuning | Implementada, no validada localmente | Fin de campaña: verificar interfaz, logs íntegros, recuperación y resumen con evidencias reales; sin repetir fits para probar presentación. |
| A02 | Excepciones de 300 líneas y empaquetado de configuraciones | Implementado en bf0494a | Fin de campaña: pruebas focalizadas, control estricto de tamaño, construir wheel y sdist aislados, verificar nueve defaults y hashes, instalación en entorno nuevo sin sobreescribir configuración de usuario. |
| A03 | Inventario de dependencias | Cobertura de declaraciones corregida; validación pendiente | Fin de campaña: comprobar regresiones de bootstrap y comparar grupos; no se ha validado instalación. Diseñar fuente única pyproject/metadata instalada, validación de versiones y reparación segura en entorno virtual; no actualizar entorno activo. |
| A04 | Inventario completo de consumidores y campos de configuración | Auditoría inicial documentada; parcial | Completar matriz clave → consumidor → efecto → firma → prueba; identificar referencias y duplicaciones reales antes de eliminar. Ver CONFIGURATION_AUDIT.md. |
| A05 | Validación de configuración y preboot | Primera implementación publicada; validación local pendiente | Primero sellar y leer evidencia final de fase 6; validar todos los YAML, tipos/rangos/duplicados/claves, errores de arranque y rutas portables sin mutar fuentes. |
| A06 | Retirar aliases core.config y core.config_schema | Aplazada por identidad científica | Tras sellar campaña, migrar todos los imports/test/monkeypatch y auditoría de referencias, no reemplazar con otra fachada; demostrar que los bundles ya publicados siguen siendo legibles sin perder contratos. |
| A07 | Configuración general, logging, predicción/demostración | Aplazada hasta revisión conjunta | Resolver duplicación de versión, semillas/rutas/GPU, campos sin efecto, rotación/retención conservadora, separar demostración si la matriz de consumidores lo justifica. |
| A08 | Reorganizar configuración científica M1 y externalizar políticas variables de fine-tuning | Configuración específica publicada; validación pendiente | Tras auditoría B01–B05 decidir qué parámetros se mantienen y cuáles cambian. Conservar contratos congelados de las campañas previas como evidencia, no configuración legacy operativa. No modificar guardas científicas obligatorias. |
| A09 | Revisión configuración M2 | Aplazada a hito C | Examinar anchor_legacy, calibration_policy, fallback histórico, expansión 783 y QA; retirar elementos sin función, renombrar por comportamiento real sin cambiar semántica, preservar particiones y releases. Fine-tuning M2 solo cuando exista implementación efectiva. |
| A10 | Validación integral y revisión de dependencias de almacenamiento | Parcial | Usuario informó cero fallos en reejecución anterior, no entregó informe completo. Mantenimiento: 102/102 protegidas, 6554 estables, 0 cambios inesperados; 88 dependencias originales. Se corrigieron 51 rutas y clasificación de 8 M2, sin confirmar reauditoría posterior. Ejecutar pruebas de regresión de cambios acumulados y suite integral una vez termine campaña; revisar omitidos e incompletos, sin declarar aprobación integral por cero fallos. No repetir limpieza por defecto. |
| A11 | Consolidar verificadores de tamaño y revisar otros aliases de core | Identificado, pendiente de revisión | Mantener auditoría estricta y distinguir diagnóstico de directorios no versionados. Revisar consumidores restantes, no ampliar alcance a otros módulos sin plan. |
| B01 | Recibir y verificar resultados finales de fase 6 | ZIP y consola recibidos; hashes internos verificados | Consola final, spatial/academic/summary, manifest, hashes, tablas, logs, checkpoints/Optuna si necesarios. Identificar estado y presupuesto real. |
| B02 | Comparación con fase 5, controles y análisis folds 3/5 | Espera B01 | OOF alineadas, RMSE/MAE/R² global y por fold, SSE, concentración de errores, rangos TRAIN/TEST, grupos/fuentes/colas/soporte químico. No excluir extremos por error ni elegir sobre TEST. |
| B03 | Tratamientos, parámetros, convergencia, poda, recursos | Espera B01 | Revisar decisiones y evidencia de coste/ganancia; no equiparar selección con causalidad. Ablaciones TRAIN-only dirigidas si se aprueban. |
| B04 | Extrapolación Ridge, robustez y nominación espacial | Espera B01 | Guardas contra controles, errores por dominio, estabilidad entre semillas y perturbaciones; no promover por ranking académico. |
| B05 | Comparación académica y siguiente refinamiento | Espera B01–B04 | Objetivos RMSE medio < 5.361 ppm, R² medio > 0.499; diferencias metodológicas y poblacionales explícitas. Propuesta con evidencia, coste, aceptación y evaluación fuera de muestra. Nueva ejecución solo con aprobación. |
| B06 | Fase 7 M1 y selección científica definitiva | Espera decisiones B02–B05 | Nominar únicamente si las guardas lo permiten; distinguir desarrollo retrospectivo, validación independiente, ajuste final y promoción. Si no hay candidato, documentar y no promocionar. |
| H01 | ZIP histórico manual ampliado | Bloqueado por cuota remota, no por ciencia M1 | Al recuperar conexión comprobar ZIP y receipt.json state=complete, SHA, bytes, miembros, restauración; 17.260 ocurrencias seleccionadas/1.106.411.667 bytes, 16.000 procesadas al último corte. El ZIP portable separado de 14 archivos ya se verificó. Mantener originales. |
| H02 | Retirada de herramientas temporales H3–H7 | Espera H01 | Tras verificar histórico, inventariar consumidores y retirar procedimientos exclusivos; conservar solo utilidades genéricas realmente reutilizadas, pruebas de integridad, restaurador de releases y contratos activos. Sin legacy ni duplicación. |
| C01 | Hito C: cierre científico M2 en rama propia | Espera cierre M1 | EDA, calidad, fuentes, particiones, tratamiento, entrenamiento, fine-tuning especializado y validación espacial de clasificación; no aplicar métricas regresivas ni intervenir ahora. |
| D01 | Hito D: inferencia individual/integrada, demostración y PDF | Espera M1/M2 | Verificar paridad de inferencia, reportes y evidencia integrada real; revisar presentación PDF y contratos de predicción. |
| D02 | E4/E5: empaquetado final, restauración y publicación | Espera D01 | Paquetes instalables, modelos y evidencias científicas; verificar hashes, restauración independiente, privacidad y derechos, autorización expresa de release. No confundir histórico privado con release. |

El resultado de fase 6 y la auditoría de configuración serán las dos entradas de la próxima toma de decisiones. No decidir de antemano eliminación de algoritmos, nuevas fuentes, alteración de guardas, cambios de presupuesto ni nuevas campañas. La falta de cuota remota únicamente aplaza H01/H02 y comprobaciones locales no aportadas; no obliga a paralizar documentación y análisis de evidencia suministrada.

## Orden al terminar la ejecución

1. Recibir resultados y verificar integridad/estado antes de actualizar checkout. Si está incompleta, diagnosticar con la identidad original.
2. Evaluar resultados científicos y completar la matriz de configuración; priorizar y aprobar cambios que afecten identidades o nuevas ejecuciones.
3. Aplicar modificaciones independientes ya publicadas y validar consola, tamaño, empaquetado y dependencias; ejecutar regresión integral de los cambios acumulados cuando corresponda.
4. Continuar por hitos B, C y D, y resolver H01/H02 al recuperar cuota, sin hacer un merge o release implícito.

## Organización documental y herramientas — continuidad aprobada

- A12: reubicación de 34 archivos de `docs/integral-refactor/` por responsabilidad, incluidos 5 catálogos operativos en `tests/catalogs/` y `src/lithiumscope/tools/inspection/catalogs/`. Conservar información histórica; revisión de redundancia y eliminación de documentos requieren evaluación posterior. Validación local de rutas, catálogos y enlaces pendiente tras campaña M1.
- A13: reorganización implementada: 54 archivos Python y dos documentos reubicados; índice de responsabilidades, consumidores identificados y catálogo actualizados. Pendiente validar ejecución local, referencias restantes y suite integral. No se retiraron herramientas; la decisión de limpieza se mantiene separada y H01/H02 siguen vigentes.
- A14: revisar infraestructura de pruebas e inspección después de scripts, incluida vigencia de catálogos de reubicación, marcadores y trazabilidad. No eliminar contratos activos sin equivalencia comprobada. Consolidación de configuración en las fases A04–A09.

### Reclasificación de docs/models — A12

50 archivos originales: 38 documentos por modelo/ámbito, 10 en otras áreas existentes y dos JSON históricos en results. Se preserva contenido; revisión de vigencia, caracteres dañados, redundancias y referencias a evidencia local queda pendiente. Consultar [inventario](../../../models/README.md). No consolidar ni eliminar documentos sin evaluación. Después de ordenar documentación, A13 scripts y A14 infraestructura de pruebas.

### A15 — Auditoría de portabilidad aprobada

Implementada en herramienta de inspección, script y CI de main, y conectada a validación local. Pendientes pruebas en entorno aislado/local, primera auditoría integral y corrección de rutas operativas antes de merge. Las advertencias documentales se revisarán durante organización de docs; la arquitectura del script se revisará en A13/A14. No activar workflows ni actualizar el checkout durante la campaña.

## Continuidad posterior al cierre de fase 6

A16: cerrado localmente. Recibo complete, 360/360 archivos, lectura histórica correcta, diagnóstico complete (184 referencias, cero sin resolver). Script temporal retirado en 71b6d1d; registro de reubicaciones conservado. A08: YAML especializado, defaults y consumidores publicados. B01–B05: auditoría reproducible ejecutada, hash coincidente y 184 referencias verificadas localmente, cero sin resolver; cuatro logs recibidos y hashes comprobados. Falta diagnóstico químico dirigido B07, diseño de ablaciones y validación independiente. B07–B10: diagnóstico químico dirigido, ampliación independiente, ablaciones/optimización adaptativa y nueva identidad aprobada antes de ejecutar. Consultar [plan detallado](M1_FASE6_CIERRE_Y_CONTINUIDAD_20261129.md) para estados, métricas, comandos y aceptación. No confundir implementación con validación local.

### Validación local posterior a la migración

HEAD probado 06fdc6e: 1556 tests, 1545 aprobados, 7 fallos, 4 omitidos, cobertura 60.25%, 336/336 módulos, arquitectura OK y 27 rutas protegidas intactas. Fallos y falsos positivos de portabilidad corregidos en 71b6d1d; pendiente nueva validación local. El grafo de dependencias detectó referencia a scripts/run_tests.py, también se corrigió su consumidor del menú. A03/A04/A06/A07/A11/A14 siguen abiertos. Ver [seguimiento de evidencias](M1_FASE6_VALIDACION_POST_MIGRACION_20261129.md).

### Segunda validación local y B07

Commit 3226365: 1561 casos, 1557 aprobados, 0 fallos/errores, 4 omitidos, 9/9 comprobaciones, 337 módulos, cobertura 59.66%, 161 criterios con evidencia asociada aprobada; validación incomplete por omisiones conocidas. Correcciones verificadas. B07: integridad y cruce OOF-EDA confirmados; 9/9 extremos del fold 5 y 47/48 del grupo problemático fold 3 fuera del soporte químico. Falta cotejo de fuente GEOROC, método, unidades y litología. Ver [diagnóstico B07](M1_FASE6_DIAGNOSTICO_QUIMICO_B07_20261129.md). No ejecutar otra campaña.

### B07 — procedencia original y restauración candidata aprobada

2982 coincidencias únicas, cuatro ambiguas; 23910 IDs cotejados, 899 entradas bibliográficas. Macusani 30009, San Rafael 25383, Cayconi 7253. Candidato metadata-only implementado; congelado intacto. Ver [restauración y fuentes](M1_GEOROC_RESTAURACION_Y_FUENTES_20261129.md). Pendiente ejecución local y cotejo de tabla primaria Macusani EarthChem 113778. No recuperar excluidos, incorporar duplicados ni iniciar entrenamiento. B08/B09 aprobados con ejecución escalonada y evidencia previa.

### Validación del candidato y auditoría integral de datos

8b18a86: candidato 10ba552ad7e7fa580968319b9483070fffc43c8a278e13e029256bcb896d46a5 generado localmente, cero fits, producción intacta, nueve pruebas focalizadas aprobadas (1.03 s). Falta revisar manifiesto y auditoría del candidato y tabla primaria Macusani; no repetir comandos ya ejecutados. B11 (propuesta registrada): auditar linaje de cada campo a través de adquisición, armonización, integración, preparación, EDA y matriz TRAIN/TEST, distinguiendo ausencia original de pérdida introducida por el software y agregando regresiones de conservación. M1 primero, M2 en su hito. Ver [restauración y lecciones de auditoría](M1_GEOROC_RESTAURACION_Y_FUENTES_20261129.md). No activar candidato ni entrenar hasta revisar evidencia y contrato.

### Verificación de los cinco archivos del candidato

Candidato 10ba552ad7e7fa580968319b9483070fffc43c8a278e13e029256bcb896d46a5: identidad y cuatro hashes verificados. 4765 filas conservadas, 111 de 114 columnas originales idénticas; solo tres metadatos restaurados, 17 campos de trazabilidad añadidos. 2982 coincidencias verificadas contra el export filtrado, cuatro ambiguas sin asignar, 118 códigos de citas utilizados resueltos en 899 entradas. Restauración candidata verificada; B07 espera Excel Macusani y B11 sigue abierto. No activar candidato ni reentrenar. Ver [verificación](M1_GEOROC_RESTAURACION_Y_FUENTES_20261129.md).

### B11 — auditoría de preparación e inferencia

Implementación incremental 684fbda, pendiente ejecución local. Revisión categórica preliminar: 134/2744 GEOROC quedan en other, con litologías informadas; revisión versionada necesaria. El diagnóstico compara la matriz congelada y candidata, exclusiones y paridad de inferencia sin fits. Falta Excel Macusani (guardar bajo data/raw/model_1/primary_sources/macusani/) y espejo Mamani original; no activar candidato. Ver [auditoría B11](M1_AUDITORIA_CICLO_DATOS_B11_20261129.md).

### B07/B11 — alcance del flujo completo M1 y evidencia local

Auditoría 313e22c: 3 pruebas aprobadas, 11/11 comprobaciones, 9/9 hashes, 3420 filas y 33 predictores idénticos salvo Rock_type. Excel Macusani: 20/20 Li y coordenadas concordantes; cinco excluidas con LOI informada y total 97.388–99.717%, sin cambio de QC autorizado. Mamani: 1788→1779, nueve filas deduplicadas históricamente, siete pertenecen a grupos no idénticos. B11 debe resolver política de calidad, tipos mixtos de CSV, normalización y deduplicación y verificar productores/consumidores de todo el flujo, incluido entrenamiento desde cero e inferencia; versionar e invalidar evidencia derivada incompatible sin alterar históricos. B11 no cerrado por éxito de paridad determinística. Ver [auditoría y decisión transversal](M1_AUDITORIA_CICLO_DATOS_B11_20261129.md). No entrenar.

### Intervención 1 B07/B11 — QC de base analítica

Diagnóstico y política de revisión implementados en bf2f419; 20 muestras cotejadas, cinco totales inclusivos en rango pese a exclusión histórica; nueve MgO b.d.l. convertidos a cero (siete retenidos y dos excluidos). No admisión ni modificaciones de valores. Pendiente verificación local, decisión de política común por fuente y censura. Ver [QC de base analítica](M1_QC_BASE_ANALITICA_20261129.md). Próxima intervención: deduplicación y reconciliación Mamani.

### Intervenciones B07/B11 — QC verificado y deduplicación

9520ee1: 11 pruebas aprobadas y diagnóstico primario review_complete, 3/3 hashes, 20/20 identidades, 0 conflictos; cinco exclusiones históricas con total inclusivo en rango, nueve MgO censurados. No se admite automáticamente ninguna fila. ff84b10: deduplicación restringida a misma fuente/archivo, origen desconocido retenido y diagnóstico Mamani por 101 campos. 1779/1779 filas históricas equivalentes, dos coincidencias múltiples idénticas y siete filas crudas distintas no representadas, una con Li. Ver [reconciliación](M1_DEDUPLICACION_RECONCILIACION_20261129.md). Pendiente validación local, revisión de solapamiento y litologías, QC común y consumidores. No regenerar congelado ni entrenar.

### B11 — deduplicación verificada y riesgo de solapamiento

8bfd0e7: 10 pruebas aprobadas, dos ejecuciones idénticas y seis hashes verificados; Mamani 1779/1779, siete no representadas. GEOROC: 2986/2986 equivalentes, 13 distintas no representadas con Li. Entre fuentes 417 pares por nombre, 279 pares en cohorte y nueve pares cruzan folds históricos; requiere revisión de independencia y política de agrupación antes de nuevo entrenamiento. Diagnóstico source_overlap implementado pendiente de validación local; no eliminar/recuperar ni reasignar folds. Ver [reconciliación](M1_DEDUPLICACION_RECONCILIACION_20261129.md).

### B11 — solapamiento ejecutado y clasificación litológica candidata

ca9696f: 2/2 pruebas y diagnóstico review_complete tras configurar PYTHONPATH; faltan archivos para hashes. 9fa6695: taxonomía opt-in reported_lithology_v1; 135 cambios en cohorte GEOROC (128 other recuperados y siete pyroxenite mal agrupadas como pyroclastic), other 134→6, unknown 430 intactas, Mamani sin cambios. Contrato histórico por defecto intacto. Pendiente pruebas y diagnóstico lithology_review local; después CSV, consolidación común QC/censura/identidad/categorías, consumidores y nueva evaluación. Ver [B11](M1_AUDITORIA_CICLO_DATOS_B11_20261129.md). No entrenar ni activar política.

### B11 — litología verificada y lectura CSV

3b9f34a: 20 pruebas, seis comprobaciones, cuatro hashes verificados; 135 cambios litológicos, 2983 mapeadas, 430 desconocidas, siete ambiguas. Política opt-in aún no activa. Lectura whole_file_v1 implementada sin modificar default, diagnóstico comparativo y tres pruebas pendientes local. Advertencia de tipos mixtos asociada a Cs_icpms; revisar paridad y memoria antes de activar. Falta evidencia source_overlap y decisión de independencia, QC/censura, consolidación y consumidores. No entrenar.

### B11 — CSV verificado y consolidación incremental

 a5a928f: 4 pruebas, 21 comprobaciones y 3 hashes aprobados; pandas 3.0.6, 402 cambios de tipo Cs_icpms sin cambio de valores, cero avisos whole_file_v1. d9bac64: política opt-in m1_reported_metadata_v1 vincula CSV y litología con esquema e inferencia, research-only y guarda de preprocesador. Diagnóstico integrado y cinco pruebas nuevas pendientes de validación local. QC/censura por fuente, identidad y agrupación, consumidores/serialización/caché y artefactos de solapamiento aún pendientes. No entrenar.

### B11 — consolidación fase 1 y candidato analítico

5dbe85b: 26 pruebas, 13 comprobaciones, dos hashes y 3420/3420 correspondencias litológicas; cuatro hashes de solapamiento también verificados. 8e6bc63: m1_reviewed_analytical_v1, snapshot separado, balance inclusivo únicamente en registros cuantificados reconciliados, tres posibles recuperaciones, dos censuradas excluidas, nueve marcadores MgO restaurados sin límite inventado. Esperado 3423 filas, 33 predictores, sin ajuste. Pendiente siete pruebas y diagnóstico local, identidad/agrupación, consumidores y firmas, admisión/autorización. Sin alterar activos.

### B11 — candidato analítico verificado y agrupación conservadora

5fd2a9f: 23 pruebas, 12 comprobaciones y cuatro hashes de diagnóstico correctos, 3423 filas y 33 predictores; tres recuperadas, nueve marcadores censurados, solo MgO y Mg_Number cambian entre comunes. Manifiesto del snapshot pendiente. 9f8e90c: agrupación candidata opt-in por coincidencia de nombre entre fuentes, 244→239 grupos esperado, 279 vínculos, 157 cambios de etiqueta; sensibilidad GEOROC por código 47 grupos, mayor 1584, no adoptar automáticamente. Pruebas y diagnóstico local pendientes. No certificar independencia ni autorizar fits. Consumidores, firmas, persistencia, publicación/depósito y admisión pendientes.

### B11 — agrupación verificada y consumidores (primera fase)

9ce5e22: 17 pruebas, diez comprobaciones, cuatro hashes, 3423 filas, 239 grupos, 279 vínculos agrupados y dry-run 5×5 equilibrado. d7aae96: ablaciones preservan preparation_policy, guardas comunes bloquean políticas y hashes research-only en preprocesador, competencia y preflight. Diez pruebas focalizadas pendientes. Inventario inicial identifica contratos incompletos de firmas/EDA/snapshots y otros consumidores; falta manifiesto original del candidato analítico. No certificar independencia ni ejecutar ajustes. Ver [B11](M1_AUDITORIA_CICLO_DATOS_B11_20261129.md).

### B11 — manifiesto analítico completo y segunda frontera de consumidores

143fd50: 20/20 pruebas aprobadas. Manifiesto y decisiones originales cotejados, identidad canónica y hash de decisiones correctos; CSV no recibido, hash informado coincide con diagnóstico local. 8f841ac: aislamiento de snapshots preparados y caché EDA M1, lector individual por política, siete pruebas nuevas pendientes local. Primera campaña propuesta de 40 fits RF/HGB con cuatro brazos y folds comunes, sin tuning ni promoción, requiere firma específica y autorización expresa. No ejecutar entrenamiento. Ver auditoría B11.

### B11 — consumidores focalizados aprobados y plan pareado

7cc1720: 24/24 pruebas, 3.71 s. f966ed3: plan no-fitting de cuatro brazos RF/HGB y cinco folds comunes, 3420 TEST OOF comparables, tres adicionales solo TRAIN según grupo, 40 ajustes propuestos. Cinco pruebas y ejecución del plan pendientes local. No se habilita entrenamiento; falta ejecutor aislado, autorización, validación de identidad y evidencia de rendimiento. Ver auditoría B11.

### B11 — plan pareado verificado y ejecutor listo para preflight

92242db: cinco pruebas y dos hashes, identidad canónica correcta, 3420 TEST únicos y sin cruces de grupos; extras TRAIN folds 1–4, reservadas fold 5. 596859e: ejecutor experimental aislado implementado, preflight sin fits por defecto y autorización explícita vinculada al plan. Diez pruebas nuevas pendientes local. Sin nueva evaluación, sin entrenamiento ordinario ni promoción. Enviar solo consola del preflight; autorización posterior.

### Corrección de ubicación de pruebas de campaña

93aa166: pytest detuvo colección antes de ejecutar pruebas por ruta no canónica tests/scientific/refinement/paired_study/test_execution_contract.py (cinco componentes; se requieren cuatro). Se trasladan pruebas de plan y ejecución a tests/scientific/experiments/test_m1_paired_plan.py y test_m1_paired_execution_contract.py, respectivamente. refinement tenía 21 módulos; ahora 20, experiments pasa de 18 a 20. Se actualizan referencias de comandos y scopes m1/training. No se cambia código científico, configuración, plan ni guardas; no se ejecutó preflight ni ajuste. Pendiente validar 15 pruebas y preflight sin fits.


### B11 — ejecutor validado; autorización pendiente

7d4b292: validación local satisfactoria según consola recibida: 15/15 pruebas en 2.90 s y execution_preflight_passed. Plan 776a70d6033d2a62bcebd4ca248e0387e4f0fd9df41bcf34d91b61b82ab25f67; firma del ejecutor ba9426104987356f54e6681bc4dca1c10f43b2c98cad9719589a22846f0d8b19. Cuatro matrices reconstruidas, 3420 filas comunes, 3423 analíticas, 239 grupos del candidato. DtypeWarning histórico del brazo B esperado. 40 ajustes previstos, cero ejecutados, sin admisión ni cambios de producción. No hace falta repetir plan o preflight ni enviar archivos adicionales. Pendiente autorización expresa del usuario para ejecutar exclusivamente la campaña de desarrollo pareada RF/HGB. No autorizar entrenamiento ordinario, ajuste final, Optuna, promoción ni workflows. La independencia bibliográfica y física sigue sin certificarse.


### B11 — campaña pareada autorizada

Usuario autorizó continuar después del preflight aprobado. Autorización limitada a 40 ajustes de desarrollo RF/HGB del plan 776a70d6033d2a62bcebd4ca248e0387e4f0fd9df41bcf34d91b61b82ab25f67, firma preflight ba9426104987356f54e6681bc4dca1c10f43b2c98cad9719589a22846f0d8b19. Ejecución local mediante paired_execution --execute --authorize-plan con identidad exacta; sin ajustes ordinarios, Optuna, final fit, promoción, workflows o merge. Cero ajustes ejecutados al registrar autorización; resultados pendientes. No se modifica código científico ni plan.


### B11 — campaña pareada completa, resultados verificados

40/40 fits, 10/10 hashes, 27360 OOF comunes + 6 extra. RF A RMSE 75.353906, C 75.522281; D 80.597004. HGB B 117.406934, D 124.629678. Sin ganancia clara de tratamiento; dos grupos concentran 94.89% SSE RF A. Macusani [30009] repartido entre folds 4/5, no independencia por depósito. Priorizar ampliación independiente de alto Li (B08), protocolo por depósito y reproducción académica comparable; RF prioritario; no ejecutar nuevo ajuste sin autorización. Ver auditoría B11.


### B08 — nueva adquisición primaria dirigida

Registrados McDermitt 2026, Dutt 2026 y Leinster 2022 en intake explícito. McDermitt prioritario, otros dos transferencia; originales aún no inspeccionados. Pendiente descarga local, inventarios, método/unidades/identidad/solapamiento y protocolo de depósito. Cero filas admitidas ni ajustes. Ver M1_EXPANSION.md.

## 30/11 — entrenamiento completado y configuración

Run training_20261130_072318_m0300_4f385550 recibido; detalle en [M1 selección y reducción](M1_SELECCION_REDUCCION_DATOS_20261129.md). A04/A05/A07/A08: reorganización física por responsabilidades publicada, valores efectivos conservados, pruebas y empaquetado pendientes. Ver [auditoría y árbol](../../../operations/CONFIGURATION_AUDIT.md). No se declara cierre de inventario exhaustivo, aliases o validación semántica. A09 permanece hito C. No nuevos fits, promoción ni CI.


## 30/11 — ajuste final del candidato

Evidencias recibidas: mejora espacial 9.31% frente al release sobre dominio restringido. RMSE académico objetivo pendiente; sobreajuste TRAIN/TEST y cola >40 ppm concentran error. Implementado ajuste dirigido XGBoost/HGB por menú existente 2 > 2 > 1, sin repetir cribado ni campaña antigua. Consolidación de diagnósticos/Excel implementada; no borrar históricos/checkpoints todavía. Pendiente validación local y ejecución; ver [decisión](M1_SELECCION_REDUCCION_DATOS_20261129.md).


## 01/12 — ajuste de cola XGBoost

Fine-tuning anterior completado (RMSE medio 7.117481; R² .626795). Aprobado último estudio acotado de ponderación TRAIN-only; control reutilizado, dos brazos XGBoost, tres intensidades exhaustivas por brazo. Ver [decisión y protocolo](M1_SELECCION_REDUCCION_DATOS_20261129.md). Pendiente pruebas, ejecución local y decisión final del candidato M1. M2 y empaquetado 3 → 6 no se ejecutan aún.

## 01/12 — cierre ponderación y nuevo ajuste RMSE

Ponderación completada sin mejora académica frente al control 7.117481 ppm / R² .626795. Último estudio dirigido al RMSE implementado: diagnóstico OOF y cinco brazos XGBoost con objetivos/transformaciones y optimización conjunta. Pruebas locales pendientes; después menú 2 > 2 > 1. No repetir cribado ni adquisición. M2, empaquetado y promoción pendientes. Ver [protocolo y cierre](M1_SELECCION_REDUCCION_DATOS_20261129.md).


## 01/12 — pendiente de empaquetado final: consolidar el flujo integral de fine-tuning M1

**Estado: aplazado al empaquetado final; no implementar ahora.** La opción existente **2 → 2 → 1** debe representar el refinamiento integral de M1, no una campaña puntual de ponderación, RMSE u otra técnica. Durante el desarrollo se permite dirigir temporalmente esa opción al experimento necesario para avanzar, pero esa implementación provisional no constituye el flujo definitivo.

Una vez cerrado científicamente M1 y conocido el método final, inventariar, ordenar y consolidar las etapas necesarias que llevaron desde el entrenamiento ordinario hasta el candidato final. Siguiendo el orden normal de ejecución de la consola, el operador debe poder reproducir el procedimiento completo: preparar y verificar el candidato de partida, ejecutar secuencialmente los refinamientos aprobados, evaluar cada etapa, recuperar checkpoints compatibles y obtener el modelo final con su evidencia y métricas. No exigir la selección manual de campañas, submenús adicionales ni identificadores históricos de ejecuciones particulares. Detectar dinámicamente los artefactos y sus identidades; reutilizar etapas verificadas y ejecutar las que falten. Conservar los experimentos negativos como evidencia histórica, sin imponer su repetición si no forman parte del método final aprobado.

La aceptación de este pendiente exige una prueba integral desde un clon limpio con los datos y entorno requeridos, incluyendo reanudación, fallos y comparación final contra la referencia académica (RMSE ≤ 5.361 ppm y R² ≥ .499 según las metas vigentes). El objetivo es reproducir el modelo que alcance dichas metas cuando exista; no garantizar ni declarar superioridad sin evidencia ni equiparar los protocolos si no son estrictamente comparables. Si no se alcanzan los objetivos, informar el resultado real y conservar el candidato válido sin promoción automática.

Esta tarea se realizará al comenzar el empaquetado final, no durante la optimización científica actual. Se conserva sin cambios el ajuste dirigido al RMSE y el menú existente. No se autoriza ejecución de empaquetado, modificación de modelos activos, merge ni release por este registro.
## 01/12 — dominio académico restringido (nuevo pendiente de validación)

Cerrado estudio RMSE sin mejora académica; mejor espacial identidad 9.009008 ppm. Aprobado dominio fijo 6–43 ppm (estimación de gráficos OASIS, no límite exacto conocido). Menú 2 > 2 > 1: verificar cohorte y folds heredados, diagnóstico sin fits, guarda de suficiencia, XGBoost único con reoptimización y comparación pareada en dominio. Validación local pendiente; no repetir adquisición, cribado ni campañas descartadas. Conservar archivos originales, evidencia histórica y tarea de consolidación integral al empaquetado. Ver [protocolo](M1_SELECCION_REDUCCION_DATOS_20261129.md).

## 01/12 — cierre científico M1 y candidato del próximo release

Campaña training_20261201_130918_m0300_c8ab98f4 completada, 3.028 muestras en 6–43 ppm; RMSE medio 4.700720, R² medio .656599, MAE medio 3.126058. Ambas metas académicas cumplidas numéricamente; mejora espacial pareada frente al release (RMSE 5.676760 vs 8.100972). Seleccionado por el usuario `xgboost__academic_domain` para el próximo release. Cierre de optimización científica, sin más campañas previstas. Ver [tabla comparativa y evidencias](M1_CIERRE_CIENTIFICO_20261201.md). Pendientes: evaluación del artefacto en Métricas, consolidación integral al empaquetar, suite completa y revisión de guardas de publicación (`release_gate_pass: false`). No activar ni publicar todavía; M2 sin cambios.

## 01/12 — apertura M2

Rama feat/m2-targeted-data-refinement desde cierre M1 bd91e7a. EDA integral M2 implementado, pendiente de validación local 5 > 1 > 2. Inventario ampliado, diagnóstico espectral, espacial y de etiquetas, cribado de material/dominio y consulta acotada STAC. Ver docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md. Sin admisión de etiquetas, fits, cambios a modelos activos o M1. Tratamiento posterior condicionado a evidencias.

## 01/12 — cierre EDA M2 y preparación dirigida

EDA cerrado (706 filas, 516 sitios, 25 conflictivos, 10 imágenes deficientes; 250 agrupaciones candidatas, 16/16 escenas, 7/8 pilotos QA). Aprobada preparación mediante 5 > 2 > 2. Implementados selección por evidencia original, hasta 120 sitios provisionales, QA10+SCL y recuperación de imágenes en copia, matriz V4 y planes TRAIN-only de identidad. Entrenamiento normal reutiliza datos tratados o ejecuta automáticamente la misma preparación antes de continuar; sin paso manual obligatorio. Pendiente ejecución local, revisar resultados y diseñar comparación de tratamientos por sitio en el entrenamiento; M1 y releases sin cambios. Ver docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md.

01/12 — preparación preventiva M2: diagnóstico antes/después de adquisición, prioridad por déficit geográfico/clase y límites de expansión, matrices TRAIN-only materializadas de 10 tratamientos poblacionales y 7 representaciones por partición; selección comparativa e integración al optimizador pendientes de la siguiente intervención. Sin fits ni cambios a TEST.

01/12 — se elimina el límite global de 120 nuevos sitios; se mantiene la selección por dominio, procedencia, independencia y cobertura. Se corrige el fixture de prioridad espacial (longitud faltante) y se añade regresión para más de 120 candidatos y separación mínima. Pendiente ejecución local.

01/12 — preparación M2 conservada. Se descarta la evaluación masiva y se sustituye por cierre estadístico y máximo 12 pruebas lineales. Pendiente ejecución manual y revisión de decisiones antes de entrenamiento.

01/12 — cierre M2 completo (408/408, 12/12), integración de entrenamiento dirigida implementada en GitHub. Pendiente tests focalizados y ejecución manual 2 > 1 > 2; no repetir el laboratorio.

01/12 — competencia M2 completa (RF 0.623058 AUC, ET 0.619980). Fine-tuning RF/ET dirigido implementado: 12 trials/estudio, validación pareada, calibración interna, sin nuevas adquisiciones ni promoción. Pendiente tests focalizados y ejecución manual 2 > 2 > 2.

01/12 — fine-tuning M2 completado (ET AUC 0.622999, AP 0.394587, GAP 0.2200). Evaluación final híbrida espectral-geográfica implementada; conserva las dos ejecuciones verificadas, cero ajustes exteriores nuevos, selección interna de peso/calibración, candidato único opcional. Nombres científicos descriptivos, IDs históricos conservados. Pendiente tests locales y ejecución directa 2 > 2 > 2; si no se justifica mejora, revisar tratamiento de datos/entrenamiento.
