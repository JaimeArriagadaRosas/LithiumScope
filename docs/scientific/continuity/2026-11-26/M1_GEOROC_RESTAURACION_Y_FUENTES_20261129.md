# M1 — restauración de procedencia y revisión B07

Aprobación: 29/11/2026. Primera etapa del plan aprobado: restauración verificable y aislada, sin modificar entrenamiento congelado, sin fits, sin cambiar QC ni activar workflows.

## Evidencia y reconciliación

- Combinado congelado SHA-256 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 (4765 filas; 2986 GEOROC).
- Armonizado histórico SHA-256 d2ff22fcf1a97e10b0674afa833bab273403f0f72c5bbb6bdf298c4f3bc96f03 (2999 filas).
- Export filtrado SHA-256 40ee961450b55f708909e5f90ba3bbb686255d3595a16507fb7d09b66c5d104e (23910 muestras, IDs únicos).
- Export original .source SHA-256 04229216274be1480c26fbe168d3bf0a5e2beebf6c950e4380e5af1e1957948f (25316 filas de lectura, 24402 con ID; 914 sin ID, incluyendo 899 referencias). Los 23910 IDs filtrados se cotejan con original tras normalizar solo representación integral .0: cero diferencias numéricas de Li y de referencia, clase de roca, ubicación y material. Hay 167 diferencias textuales de nombres entre exports; no se asume identidad por nombre únicamente.

Cruce del filtrado con histórico mediante muestra exacta (strip), concentración y centro de coordenadas a ocho decimales: 2991/2999 coincidencias únicas en armonizado, ocho ambiguas; 2982/2986 únicas en combinado, cuatro ambiguas, cero sin coincidencia. Ningún ID único reutilizado. No asignar las ambiguas arbitrariamente. 119 valores distintos de CITATIONS en coincidencias únicas (no equivale necesariamente a 119 publicaciones independientes). 2915 rótulos de roca simples, 417 NOT GIVEN que permanecen desconocidos; el resto se revisa con reglas conservadoras.

El armonizado fue generado históricamente en Scientific-Lab antes de las mejoras de trazabilidad. El código vigente ya mapea ID, cita, clase de roca, ubicación y setting. Se amplía la conservación de comentario, textura, alteración y mediciones crudas de LOI, agua y volátiles, y derivación conservadora de Rock_type. No inferir edad, Arc ni Domain a partir de GEOROC.

## Fuentes primarias

- 30009: Ramírez-Briones et al. (2025), Petrogenesis of Volcanogenic Sedimentary Lithium Ore in the Neogene Macusani Volcanic Field, Puno, Peru. DOI https://doi.org/10.1093/petrology/egaf041. Nueve extremos: tobas volcánicas de Macusani. Dataset asociado, CC-BY-4.0: https://doi.org/10.60520/IEDA/113778; https://ecl.earthchem.org/view.php?id=3778. Su ficha informa XRF de óxidos después de determinación de LOI e ICP-MS de trazas. Archivo 3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx. Cotejar muestra/valor antes de certificar método individual o recuperar excluidos. Es la misma publicación: recuperación de procedencia, no holdout independiente.
- 25383: Harlaux et al. (2021), The upper Oligocene San Rafael intrusive complex (Eastern Cordillera, southeast Peru), host of the largest-known high-grade tin deposit. DOI https://doi.org/10.1016/j.lithos.2021.106409. Granitos, greisen, lamprófidos, metasedimentarias; no confundir con Macusani.
- 7253: Sandeman y Clark (2004), Commingling and mixing of S-type peraluminous, ultrapotassic and basaltic magmas in the Cayconi volcanic field, Cordillera de Carabaya, SE Peru. DOI https://doi.org/10.1016/j.lithos.2003.12.005.
- Publicación relacionada 2026: https://doi.org/10.1007/s00126-026-01458-z; investigar solapamiento de muestras, métodos y materiales antes de considerar independiente.
- Ninguna LOI informada en ambos exports GEOROC. No renormalizar o alterar sumas para recuperar las cinco excluidas. Método/CRS individual no certificado.

## Implementación publicada

7896a91 y b3acc80: candidato mediante infraestructura existente de snapshots, verifica hashes de tres entradas y 23910 identidades originales, conserva coincidencias únicas, separa índice bibliográfico de filas. Salida results/dataset_candidates/m1_metadata/<identidad>/{dataset.csv,linkage.csv,bibliography.csv,metadata_audit.json,manifest.json}. Conserva filas, orden, mediciones y coordenadas. Completa solo Rock_type, Location y Geochemistry Reference faltantes, además de trazabilidad; Rock_type es la única variable predictiva de las 33 actuales modificada. No usar citas o identificadores como predictores. Congelado y configuración activa intactos. No nuevos fits.

Desde raíz del checkout:
```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m lithiumscope.datasets.management.sources.georoc_metadata_candidate
python -m pytest tests/scientific/refinement/test_georoc_metadata_candidate.py tests/reliability/persistence/test_georoc_provenance_contract.py tests/scientific/data_quality/test_frozen_model_1_input.py -q
```

Enviar metadata_audit.json, manifest.json, salida de consola y pruebas. El cruce descriptivo se ejecutó con archivos recibidos. El módulo integrado y las nueve pruebas focalizadas se ejecutaron correctamente en Windows; falta revisar el manifiesto y la auditoría del candidato. La suite integral posterior a estos cambios sigue pendiente. No seleccionar candidato como fuente activa.

## Plan aprobado, etapas restantes

1. B07: cotejar tabla primaria Macusani con 20 muestras combinadas, cinco excluidas y nueve extremos. Revisar LOI, base analítica, Fe, material, técnica Li y censura. Si procede recuperación, crear versión separada, QC trazable, sin alterar congelado.
2. B08: inventariar fuentes independientes de roca total en dominios enriquecidos, distinguir nuevos registros de duplicados GEOROC/Mamani; licencia, métodos, grupos por publicación y depósito, cobertura química, aceptación previa al entrenamiento.
3. B09: ablaciones controladas, primera solo metadatos con mismas filas/particiones y parámetros; luego QC certificado, ponderación de grupos/cola, transformaciones, coordenadas y regularización. Señal de soporte químico calibrada exclusivamente en TRAIN, no probabilidad ni exclusión automática de TEST.
4. Presupuesto diferenciado y parada adaptativa por mejora interna y coste, límites predeclarados. RF/HGB prioritarios, CatBoost conservado con coste revisado, Ridge experimental separado. No seleccionar en TEST exterior ni relajar guardas.
5. B10: nueva identidad de campaña y autorización de ejecución; fase 7 solo con candidato elegible y evaluación independiente. No promoción automática.
6. A03/A04/A06/A07/A11/A14: completar configuración general, recursos, dependencias y consumidores; M2, merge, empaquetado final aplazados. No subir datos del usuario a GitHub.


## Validación local de la restauración y lección de la auditoría

Consola recibida el 29/11/2026: pull fast-forward de 3226365 a 8b18a86, generación del candidato 10ba552ad7e7fa580968319b9483070fffc43c8a278e13e029256bcb896d46a5 en results/dataset_candidates/m1_metadata, reused=false, fits=0, production_changed=false. Las nueve pruebas focalizadas aprobaron en 1.03 s. La ejecución local está confirmada por la consola; todavía no se han recibido metadata_audit.json ni manifest.json de este candidato para revisar sus hashes y recuentos finales. No se ha activado como entrada de entrenamiento. No confundir restauración candidata con corrección aplicada al dataset congelado ni con mejora predictiva demostrada.

### Por qué se descubrió tarde

La pérdida de metadatos corresponde a la armonización histórica y no demuestra errores en las concentraciones medidas. Las auditorías anteriores revisaron adquisición, distribuciones y faltantes del conjunto procesado, imputación, transformaciones, calidad, validación y rendimiento; no cotejaron de manera suficientemente exhaustiva la información de cada campo con la fuente original a través de todas las etapas. Un campo desconocido en el EDA no fue investigado sistemáticamente para distinguir ausencia en origen, pérdida durante integración y formato no reconocido. El diagnóstico de errores OOF por fold, dominio y muestra motivó el cotejo con la fuente primaria que identificó esta omisión. Los experimentos previos conservan validez respecto de su contrato y cohorte; no prueban ausencia de limitaciones de linaje ni superioridad de la restauración.

### Auditoría transversal del ciclo de vida (nuevo pendiente B11, propuesta registrada)

Antes de otra campaña, auditar de extremo a extremo: adquisición/export original y filtrado, armonización, integración/deduplicación, preparación/QC/censura, EDA, características y matriz por fold. Para cada campo y etapa registrar fuente, identidad, unidad, método si consta, disponibilidad, regla aplicada, pérdidas de información justificadas/no justificadas, conflictos, cobertura por dominio, trazabilidad de exclusiones y hashes. Distinguir faltantes en origen de pérdidas introducidas por el software. Verificar identidad por observación, no solo recuentos globales; impedir joins ambiguos, preservar metadatos originales y separar campos predictivos de auditoría. Comprobar correspondencia con el contrato de inferencia y transformaciones aprendidas exclusivamente en TRAIN. Conservar controles congelados y evaluar cambios por ablación, no seleccionando sobre el TEST exterior observado. Extender la revisión a todas las fuentes M1, no exclusivamente GEOROC; M2 queda para su hito separado. Diseñar comprobaciones de regresión que detecten pérdida no autorizada de metadatos y cambios de valores, cobertura, unidades o membresía. No declarar auditoría concluida ni autorizar ajustes por el mero éxito de las nueve pruebas. Prioridad: B07/B11 y evidencia primaria antes de B08/B09/B10; integrar pendientes de configuración y recursos sin alterar experimentos sellados.

Próxima evidencia: metadata_audit.json y manifest.json del candidato ya generado, y Excel primario EarthChem 3778. No repetir la generación ni pruebas focalizadas sin motivo. El nuevo registro documental no cambia código ni configuración.


## Verificación independiente del candidato recibido

Candidato 10ba552ad7e7fa580968319b9483070fffc43c8a278e13e029256bcb896d46a5. Se recibieron los cinco archivos; cuatro hashes de artefactos y hash canónico de identidad coinciden. SHA-256 del dataset 7bee44de5c8e247d248e17eab1cfd2e2caab4bff63e2a7b8dc50c1c50a31cfd5. Se compararon directamente las 4765 filas y 114 columnas originales con el congelado verificado: 111 columnas idénticas como texto incluyendo faltantes, únicamente Location (2982), Rock_type (2498) y Geochemistry Reference (2982) cambian, 17 columnas nuevas de trazabilidad (total 131). Las 1779 filas Mamani conservan sus 114 campos originales. Misma membresía, orden, química, coordenadas y QC histórico.

Linkage: 2986 posiciones congeladas distintas; 2982 coincidencias únicas con IDs y posiciones de fuente distintos; cuatro ambiguas sin asignar. Se compararon directamente las posiciones originales del export filtrado con linkage y candidato: los 2982 IDs normalizados y los ocho campos fuente (cita, clase de roca, ubicación, setting, comentario, textura, alteración y Li crudo) coinciden. Los 118 códigos de citas utilizados por las coincidencias únicas están incluidos en el índice de 899 referencias únicas. No equivale a 118 estudios independientes certificados. Método y CRS siguen desconocidos; LOI, agua total y volátiles no informados en las filas recuperadas.

En las 3420 posiciones de la cohorte histórica (2744 GEOROC y 676 Mamani), los campos GEOROC restaurados tienen cobertura: Rock_type 2314/2744 (84.33%), 71 etiquetas crudas distintas; Location y Geochemistry Reference 2740/2744 (99.85%). Las nueve muestras extremas de Macusani tienen etiqueta TUFF. No confundir las 71 etiquetas con categorías finales del modelo: revisar reglas de normalización y paridad con inferencia en B11. El único predictor restaurado del contrato de 33 es Rock_type. Los otros campos son trazabilidad. No se certifica mejora del error ni independencia de publicaciones.

Se considera verificada la restauración candidata y sus nueve pruebas focalizadas; la configuración de entrenamiento permanece intacta. B07 aún requiere cotejo individual con Excel primario Macusani (EarthChem DOI 10.60520/IEDA/113778). B11 permanece abierto y debe revisar pérdida de campos, normalización categórica, integridad de la matriz e independencia por publicación y depósito en todas las fuentes M1. No promover candidato, modificar QC, entrenar ni repetir comandos previamente aprobados. No se publican datos ni archivos privados.

## Alcance obligatorio en próximos entrenamientos completos del M1

La restauración y sus hallazgos pertenecen al ciclo de datos común, no únicamente a fine-tuning. Se registran como requisito transversal de cualquier reconstrucción/entrenamiento desde cero, con nueva identidad de dataset, contrato de preparación y evidencia derivada; validar todos los consumidores hasta inferencia y release. Mantener históricos intactos, no activar candidato sin autorización ni asumir mejora predictiva. La auditoría local aprobó 11/11 comprobaciones y 3/3 pruebas; el Excel primario Macusani y el espejo Mamani recibidos revelan limitaciones adicionales de QC y deduplicación. Ver [B11: verificación y alcance transversal](M1_AUDITORIA_CICLO_DATOS_B11_20261129.md).
