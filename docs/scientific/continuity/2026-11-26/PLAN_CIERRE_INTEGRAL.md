# Plan vigente de cierre integral — precisión aprobada el 28/11/2026

Este plan coordina el cierre del software, M1 y M2. No renumera las fases científicas históricas de M1 ni reemplaza sus contratos, presupuestos o guardas. Los planes anteriores quedan como antecedentes. El empaquetado definitivo y release final requieren ambos modelos definitivos y validación integrada; el cierre de M1 no autoriza publicarlos.

## Hitos generales y estado actual

| Hito | Alcance | Estado al 28/11 |
|---|---|---|
| A | Preparación del software y evidencias | En curso: E1 ejecutada, E2 parcialmente validada, E3 implementada pendiente de validación local |
| B | Cierre científico M1 | Refinamiento implementado pendiente de validación; preflight real 101 entradas verificadas; ejecución bloqueada durante mantenimiento |
| C | Refinamiento integral M2 | Pendiente, después de cerrar M1, en rama de trabajo propia |
| D | Cierre integral y release definitivo | Bloqueado hasta cierre de M1 y M2 |

A y B se pueden preparar en paralelo. No cambiar el checkout si hay un entrenamiento activo; no iniciar nuevos entrenamientos hasta revisar el mantenimiento. M1 y M2 mantienen sus propias fases y métricas; no confundir los números del flujo de empaquetado con las fases científicas.

## Hito A: flujo 3 → 6 (único, sin submenú)

| Etapa interna | Alcance | Estado |
|---|---|---|
| E1 | Diagnóstico, inventario, dependencias y privacidad | Implementada y ejecutada; reauditoría pendiente |
| E2 | Limpieza de evidencias obsoletas, plan explícito y respaldo verificado | Limpieza de caché ejecutada; revisión de dependencias y duplicados pendiente de reauditoría |
| E3 | Organización de evidencias conservadas y corrección de productores de logs/resultados, portabilidad y migración histórica verificable | E3.1–E3.4 implementadas y revisión estática focalizada completada; validación local pendiente |
| E4 | Empaquetado definitivo (modelos, evidencia científica y antecedentes) | Diferida hasta cierre de M1 y M2 |
| E5 | Verificación de paquetes, integridad, privacidad y restauración | Diferida hasta E4 |

Al completar E3 se pausa la ampliación del flujo. Puede seguir utilizándose el mantenimiento ya validado, protegiendo las referencias científicas, las nuevas ejecuciones y los originales con contratos de integridad. No producir el empaquetado definitivo durante el trabajo de M1 o M2. No eliminar releases anteriores sin decisión explícita. El script temporal de saneamiento se retira solo tras verificar la migración; no se usa para alterar evidencia congelada.

## Hito B: M1

Conservar evidencia de la competencia de fase 5.4 y evaluar su resultado. Revisar las métricas, guardas, OOF, errores y parámetros antes de congelar el diseño de fase 6. Realizar fine-tuning focalizado y validación científica/funcional de fase 7; preservar el mejor candidato elegible, sin reemplazar un modelo superior por uno peor. Objetivo académico: superar RMSE medio 5.361 ppm y R² medio 0.499 bajo protocolo comparable; no confundir este objetivo con la elegibilidad de release ni afirmar validación externa inexistente. Si el objetivo no se logra, documentar limitaciones y seleccionar solo un candidato científicamente elegible. Cerrar y congelar identidad, modelo y evidencia de M1 antes de abrir el trabajo de M2. No publicar el release integral en este punto.

## Hito C: M2

Crear rama propia tras cierre de M1, sin modificar su identidad congelada. Auditar estado de referencia, metodología, EDA, fuentes, preparación, calidad, representatividad, particiones y riesgos de leakage; revisar tratamientos y experimentos, integrar los aceptados, ejecutar entrenamiento general, fine-tuning especializado y validación/selección definitiva. Aplicar el mismo rigor, no las mismas técnicas de regresión: clasificación y prospectividad espacial requieren sus propios endpoints, métricas, calibración, validación y comparadores. Reutilizar infraestructura común; plan y presupuesto científicos se concretarán con evidencia de M2. M2 actual no se declara definitivo por anticipado.

## Hito D: cierre integral

Una vez cerrados ambos modelos: validación de inferencia individual e integrada, demostración, validación integral de software, reanudación de E4 y E5, revisión de paquetes instalables y de evidencia final e histórica, hashes y restauración en otro entorno, privacidad y derechos de redistribución. Publicación solo con aprobación explícita. El release final contiene M1 y M2 seleccionados y verificados, cada uno con su propia procedencia.

## Disciplina de seguimiento

En cada intervención de desarrollo informar: hito general, fase científica o etapa interna pertinente, estado real (pendiente, implementado, validado, bloqueado, cerrado), evidencia que lo justifica, limitaciones y siguiente paso. Si hay trabajo paralelo, mostrar ambas líneas. No marcar implementado como validado ni confundir avance de código con resultado local. Actualizar state.json y documentos al cambiar de etapa; mantener CI automática exclusiva de main y commits de trabajo con [skip ci].

Siguiente acción vigente: validar localmente los contratos de almacenamiento, logging, arquitectura, EDA y refinamiento M1 según EVIDENCE_LIFECYCLE.md; después ejecutar 3 → 6 sin confirmar mutaciones en la primera pasada y revisar el inventario/cierre antes de aplicar cambios explícitos. H3–H7 requiere revisar el mapa y derivados reales, sin afirmar restauración hasta ejecutarla. No iniciar fine-tuning hasta revisar el cierre de integridad y autorizar su ejecución. El respaldo histórico portable es una excepción privada, no E4/E5. No se ha validado localmente el HEAD actual.

Actualización posterior: validación focalizada 169 aprobadas, una omitida, Ruff y tamaño aprobados; vista previa de 3 → 6 sin regresiones y 102/102 entradas críticas. Siguiente pasada, tras validar el nuevo contrato de CLI: mantenimiento automático conservador sin preguntas para caché, copias y archivo privado de fixtures. Retirada de originales y traslados científicos reservados. Consultar la última sección de EVIDENCE_LIFECYCLE.md, que sustituye las instrucciones de confirmaciones repetidas.

## Estado operativo posterior al commit d76e6e9 (28/11/2026)

- A: E1 ejecutada; E2/E3 reorganización y limpieza local efectuadas, incluyendo resultados por responsabilidad, tests y logs. Los 102 insumos críticos se verificaron localmente antes del push. El checkout actualizado requiere nueva validación integral y reauditoría 3 → 6; no se declara cerrado A hasta revisar ambos resultados.
- B: la competencia 5.4 produjo el run `training_20261128_113054_m0300_84bb154a` en estado parcial. Se recuperaron localmente 46 entradas de parámetros y se conservó el diagnóstico. Revisar su evidencia y ejecutar preflight sin ajustes después de validar A. No repetir la competencia ni activar candidatos por defecto. Fase 6: pipeline de desarrollo implementado, ejecución explícitamente bloqueada; fase 7 pendiente. No alterar cohortes, folds, guardas ni presupuesto por la reorganización.
- C/D: sin cambios; E4/E5 y release definitivo siguen diferidos.
- Histórico extraordinario: H3–H7 de la selección de 14 archivos completados y verificados. El ZIP manual ampliado privado seleccionó 17.260 archivos (1.106.411.667 bytes); último progreso observado: 16.000 procesados. La cuota remota se agotó antes de verificar el cierre. Pendiente comprobar ZIP, receipt.json con state=complete y hashes; conservar originales y herramientas de recuperación hasta entonces. No bloquea la preparación estática del hito B ni equivale a E4/E5.
- Siguiente: corregir consumidores de rutas congeladas, validar contratos desde GitHub, luego git pull --ff-only y validación local opción 5 y 3 → 6, revisar cierre y preflight M1 2 → 2 → 1. Solo después de aprobación científica se habilitará la ejecución de fase 6.


## Seguimiento de campaña M1 en ejecución — 29/11/2026

La selección 2 → 2 → 1 mantiene un único flujo sin submenús: verificación, diagnóstico de identidad, reanudación o ejecución y consolidación. El fragmento de consola aportado el 29/11 termina en CatBoost, fold 5, trial terminal 4/16. Es un corte preliminar, no un resultado definitivo: 228/240 intentos espaciales terminales (179 completos, 49 podados), 14/15 folds exteriores evaluados. No se observan intentos fallidos en el fragmento. Random Forest: RMSE por fold [14.5269, 12.2309, 36.7723, 9.9259, 332.0793] ppm; HGB: [16.4066, 11.1007, 38.3794, 9.7579, 333.9718]; CatBoost: [16.1421, 16.9831, 43.6193, 13.2192], fold 5 pendiente al corte. La selección interna favoreció tratamientos rare_group en 11/14 folds (6 sqrt, 2 bounded_log, 2 nonnegative, 1 no_coordinates); todos los RF eligieron rare_group_sqrt. No equivale a causalidad ni a mejora exterior frente a fase 5.

### Intervención de presentación independiente

La consola se compacta en CLI: preparación repetida resumida, progreso de intentos sobre una línea en terminal interactiva, salida espaciada en redirección, mejor objetivo, métricas por fold, resumen por familia y cierre espacial/académico desde tablas verificadas. Los mensajes originales y los parámetros de Optuna se envían al log de operación. Los errores, bloqueos y recuperación permanecen visibles. No se alteran firmas científicas, datos, presupuestos, checkpoints, selección ni promoción. No actualizar el checkout en pleno entrenamiento; aplicar después del cierre o interrupción natural. Pruebas locales de interfaz pendientes.

### Auditoría científica posterior (sin nuevas ejecuciones autorizadas)

1. Sellar y verificar manifiestos de spatial, academic, summary y los checkpoints/DB Optuna asociados; conservar los logs y reportes; documentar fallos y omisiones.
2. Comparar OOF de fase 6 con fase 5 y referencias congeladas usando exactamente las mismas observaciones y folds. RMSE/MAE/R² medios y globales, delta SSE pareado, mejoras y retrocesos por fuente, grupo y cola; no excluir fold 5 para seleccionar.
3. Investigar folds 3 y 5: rangos train/test de Li, extremos, soporte químico, grupos y fuentes, concentración del SSE por fila y dominio; distinguir error de medición, desplazamiento de dominio y limitación de representación/extrapolación. No eliminar valores extremos únicamente por error.
4. Revisar tratamientos y parámetros seleccionados por fold; distinguir selección y asociación de efecto causal; analizar componentes del objetivo, curvas de convergencia, poda, coste y estabilidad. Diseñar ablaciones controladas TRAIN-only si procede, sin cambiar folds retrospectivamente.
5. Evaluar Ridge químico, soporte fuera de rango, robustez de semillas, sensibilidad física y guardas de nominación; revisar si algún candidato supera controles sin empeorar dominios críticos.
6. Comparación académica separada: RMSE medio < 5.361 ppm y R² medio > 0.499 como objetivos numéricos, no certificación de equivalencia con los 681 casos de referencia. Revisar diferencias poblacionales/metodológicas, controles académicos, brechas y mejoras dirigidas. No usar métricas académicas para seleccionar candidato espacial.
7. Proponer refinamiento dirigido según resultados, con hipótesis, evidencia, coste, criterio de aceptación y verificación fuera de muestra. No lanzar nueva campaña, ajuste final, promoción ni release sin aprobación. Fase 7 pendiente; no intervenir en M2 ni empaquetado histórico.

Evidencias solicitadas al finalizar: salida final de consola, directorios spatial_*, academic_* y summary_* de la campaña correspondiente, manifiestos y tablas, informes de optimización y logs de operación. Para el análisis de trials individuales y reanudación, conservar las bases SQLite y los checkpoints, sin incluir datos privados innecesarios.

## Registro vigente de pendientes y auditoría de configuración — 29/11/2026

Para evitar perder intervenciones aplazadas, consultar [PENDIENTES_VIGENTES.md](PENDIENTES_VIGENTES.md) como registro operativo actual y [auditoría de configuración](../../../operations/CONFIGURATION_AUDIT.md) para la matriz técnica. Commit bf0494a: se retiran excepciones de tamaño, se explicitan defaults distribuibles y se completa inventario de dependencias, sin modificar configuración científica. Pendientes pruebas locales y empaquetado aislado; no actualizar durante campaña. Las decisiones siguientes se adoptarán tras resultados finales M1 y revisión de configuración. Las descripciones anteriores son cronológicas, no sustituyen el registro vigente.

### Organización documental aprobada

La documentación de la refactorización se distribuye por responsabilidad; consultar [índice general](../../../README.md). Los catálogos operativos pertenecen a pruebas e inspección, no a documentación ni configuración general. A12–A14 del registro vigente cubren validación, revisión documental, scripts y pruebas. No actualizar el checkout durante fase 6.

## Actualización vinculante tras conclusión de fase 6 (29/11/2026)

La campaña está completa. El [cierre y plan aprobado](M1_FASE6_CIERRE_Y_CONTINUIDAD_20261129.md) reemplaza las instrucciones preliminares anteriores. Primero aplicar/verificar la reorganización, completar insumos y auditorías; B07–B10 preceden B06. No repetir fase 6 ni promover o fusionar main.
