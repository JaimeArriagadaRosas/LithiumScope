# M1 — revisión de control de calidad según base analítica

Intervención 1 de la continuidad B07/B11, 29/11/2026. Alcance transversal: toda reconstrucción y entrenamiento futuro del M1, no solo fine-tuning. Candidato aislado, cero fits, sin modificar datos, configuración activa, umbrales ni modelos históricos.

## Evidencia primaria

Libro EarthChem 3778 (DOI 10.60520/IEDA/113778), SHA-256 ee8a26efb260015035930bc5199e4f94fd078b8dabccfd839aaeec9305ba1666; 29 muestras de roca total, 20 reconciliadas con publicación GEOROC [30009]. Hojas 2 Samples, 3 Data y 4 Primary Analytical Metadata verificadas. Diez óxidos por XRF (código 1, WT%), LOI por ignición (código 2, WT%), Total calculado (8, WT%), Li por ICP-MS (3, microgramos/gramo equivalentes a ppm). Otros trazas usan técnicas diferentes; no asumir método único por el nombre de columna.

En las 20 coincidencias: identidad, Li y coordenadas concordantes; Fe histórico expresado como equivalente Fe2O3 a partir de FeOT. Diferencia máxima absoluta entre los componentes numéricos de óxidos y los publicados: 0.004805656852 puntos porcentuales aproximadamente; diferencia máxima entre suma histórica y suma de componentes cuantificados de origen: 0.004805656852; cierre de suma de cuantificados más LOI contra Total publicado: 2.85e-14 como máximo (redondeo numérico). No inferir que esas diferencias son incertidumbre instrumental. Cotejo local de la fuente, no validación de todo GEOROC.

15 pasan QC histórico; cinco excluidas por suma sin agua inferior a 94: MAC-049/050/051/052/053, total publicado 99.7174/97.3876/97.7768/97.4549/97.5583. Los 20 totales publicados están en 94–102. Sin embargo, la base con LOI es distinta de la suma sin agua; no aplicar como reemplazo automático.

Nuevo hallazgo: MgO está indicado como b.d.l. en nueve muestras (008B, 011B, 025, 038, 039, 040, 048, 049, 050): siete retenidas históricamente y dos excluidas. Se corrige el recuento preliminar de ocho. En el combinado estos valores figuran como cero. El módulo reproduce el recuento desde la fuente; no confundir cero con límite de detección, no inferir límite numérico. Ningún cambio de predictores. No tratar el total calculado con componentes no cuantificados como cierre físico completo.

## Política candidata, no activa

1. Conservar suma histórica y total informado como campos separados; exigir evidencia de publicación, unidades, técnica, base y correspondencia de muestra para comparar.
2. No sumar LOI universalmente, no normalizar a 100, no reconstruir totales a partir de óxidos incompletos, no usar Li para decidir QC.
3. Separar balance reconciliado de balance con componentes bajo límite sin cuantificar; conservar el token y el valor histórico, no imputar ni sustituir por cero. Resolver política de censura como etapa aparte y aplicar transformaciones aprendidas solo en TRAIN.
4. Registrar divergencias de Fe y todos los componentes numéricos. Tolerancia de cotejo 0.01 puntos porcentuales, no umbral de aceptación científica ni incertidumbre; límites 94–102 usados solo para comparación con QC histórico. Sin evidencia suficiente, revisión obligatoria. No autorizar admisión automáticamente.
5. Una eventual nueva política de admisión deberá ser predeclarada por convención de fuente, validada para Mamani y GEOROC, reproducible y versionada. Mantener controles y artefactos históricos; nueva identidad, matrices, particiones, EDA, modelos y evaluación cuando se autorice un nuevo entrenamiento. No incorporar nueve filas adicionales del libro sin revisar target, química y duplicación. No usar esta publicación como holdout independiente.

## Implementación incremental

Commit bf2f419: función de evidencia analytical_balance.py, diagnóstico primary_qc.py con comprobación de hashes del candidato/libro, cruce por ID de fuente y muestra, cotejo de Li y coordenadas, unidades y métodos, comparación de balances y componentes, informes CSV/JSON y manifiesto de hashes. Siete pruebas parametrizadas cubren balance, censura y bloqueos por inconsistencia, ausencia, identidad o base no verificada. No modifica producción ni la función apply_quality_control. Validación del módulo y tests en Windows pendiente.

Desde raíz:
```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/refinement/test_m1_analytical_balance.py -q
python -m lithiumscope.model_1.diagnostics.primary_qc
```
Salida results/model_1/diagnostics/primary_qc/audit_<id>, enviar la carpeta. No entrenar. Siguiente intervención después de revisar resultados: deduplicación/reconciliación Mamani, después categorías, lectura CSV, consolidación de contrato común y consumidores. B07/B11 permanecen abiertos.

## Corrección del lector de métodos

Validación local 9b9b3de: siete pruebas aprobadas (1.04 s); ejecución primaria falló antes de generar informes por lectura posicional de las primeras tres columnas de la hoja 4 Primary Analytical Metadata. El libro original tiene encabezados METHOD CODE, PARAMETER, una columna vacía y TECHNIQUE. Se corrige resolución de encabezados únicos y verificación de una técnica por par código/parámetro; no se relaja la validación de métodos. Se añaden cuatro pruebas de regresión (separador vacío, técnica incorrecta, método duplicado y encabezado duplicado). Revisión directa de los archivos adjuntos con pandas confirmó posiciones 0,1,3, los 13 métodos requeridos, 29 muestras primarias, 20 coincidencias, ninguna diferencia de balance/componentes fuera de la tolerancia 0.01 y nueve MgO b.d.l. históricos a cero (7 retenidos y 2 excluidos). No constituye ejecución integral del módulo en Windows. Repetir únicamente pruebas específicas y diagnóstico después de pull. Sin cambio de datos ni QC activo.

## Ajuste de las expectativas de regresión

Validación local 4119c82: nueve aprobadas y dos fallos de aserción (2.40 s). La validación rechazó correctamente técnica incorrecta y método duplicado con `Primary method metadata mismatch: SiO2`, pero la expresión de pytest esperaba `primary method` (minúscula). Se corrigen las expectativas exactas por caso, manteniendo sin cambios el validador y las reglas analíticas. Se comprobó nuevamente en el libro adjunto que las posiciones de encabezado son 0, 1 y 3 y los 13 pares código/parámetro/técnica concuerdan. Pendiente repetir once pruebas y ejecutar el diagnóstico integral local; todavía no hay informe de esta ejecución. No entrenar.

## Validación final de la revisión primaria

Commit 9520ee1: 11/11 pruebas aprobadas (2.09 s), audit_3df7fd49a7f0473f90e078bcf3745a26, review_complete. Se recibieron los cuatro archivos y verificaron los tres hashes del manifiesto. Reporte SHA-256 44931f75702447527f5537c7181bf824cd8bbeb7a7f654c497efcb738e7cac17. Crosswalk de 20 identidades únicas; 11 balances reconciliados y nueve con componentes no cuantificados; 0 conflictos fuera de tolerancia. Diferencia máxima absoluta de componente 0.004805656852009399 puntos porcentuales, suma histórica 0.004805656851971207, cierre publicado 2.842170943040401e-14. 15 admitidas por QC histórico y cinco excluidas con total inclusivo en rango; nueve MgO b.d.l. históricos a cero, siete retenidos y dos excluidos. Sin nuevos fits ni cambios de producción. Revisión primaria verificada; no constituye adopción de nueva política QC, autorización de admisión ni validación científica. Incorporación de reglas de base/censura al contrato común M1 sigue pendiente. No repetir diagnóstico ya verificado.

## Política candidata integrada (sin admisión definitiva)

8e6bc63: m1_reviewed_analytical_v1 ensaya balance inclusivo solo en 11 registros Macusani cuantificados y reconciliados. Tres exclusiones candidatas recuperadas (MAC-051/052/053); dos con MgO b.d.l. (049/050) permanecen excluidas. Nueve ceros históricos se restauran a marcador bdl sin límite supuesto, siete en cohorte previa. Total histórico preservado y balance efectivo separado, ninguna normalización. El resto usa QC histórico sin certificar base; política research-only, validación local pendiente. Ver auditoría B11 para comandos y limitaciones. No modificar producción ni entrenar.

## Validación de la consolidación analítica

5fd2a9f: 23/23 pruebas (2.80 s), 12/12 comprobaciones, 4/4 hashes del diagnóstico audit_c77f33f581ea450aa366fefc784e387a. Reporte SHA-256 2c53f2e7836af437df1a664a2015f0d5253edebdf998fb09325fd23a8238f674. Snapshot local 157dac1f029576df2a803971fb6dd4d76dbb4d13ee8e3eb60666610af97b0736, dataset SHA-256 093462406df09844711222144de8bb1c2d06fcc32f31957961d3246b5a7f5c82 según informe local; manifiesto del snapshot no recibido. Se verifican 20 decisiones (11 balances inclusivos, nueve marcadores bdl), 15 eventos de censura (nueve nuevos MgO sin límite ni sustitución; seis históricos), 1342 exclusiones: 1073 objetivo y 269 QC (157 bajo, 3 sobre, 109 faltantes/no interpretables). Cohorte 3423×33, tres recuperadas 3749–3751, cero retiradas, 244 grupos; siete MgO retenidos a faltante, cambios solo MgO y Mg_Number entre filas comunes, paridad determinística aprobada. Sin fits. La evidencia local de snapshot está pendiente de cotejo externo; no confundir manifiesto de diagnóstico con manifiesto del dataset. Candidato experimental, no admisión científica final ni generalización de QC a otras fuentes.

### Cotejo externo del manifiesto analítico

Recibidos manifest.json y primary_decisions.json originales. Identidad SHA-256 recalculada mediante JSON canónico: 157dac1f029576df2a803971fb6dd4d76dbb4d13ee8e3eb60666610af97b0736. Manifiesto SHA-256 e5323d56c34cbeb52f92f6d67208db0fb95a216034ca73b4489b693058f3c7c6; decisiones SHA-256 11cec004b6093161b7272b198bab15d8856145306d17fb9433dbdf534977ca39 coincide con artifacts. 20 posiciones únicas, 11 balances cuantificados, nueve marcadores restaurados, tres recuperadas 3749–3751, dos excluidas 3747–3748. Hash de dataset.csv declarado 093462406df09844711222144de8bb1c2d06fcc32f31957961d3246b5a7f5c82 coincide con diagnósticos locales que verificaron el snapshot; CSV no recibido ni rehasheado externamente. Documentación requerida completa; no repetir ni enviar CSV. No certifica admisión científica.
