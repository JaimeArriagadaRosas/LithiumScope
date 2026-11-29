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

Enviar metadata_audit.json, manifest.json, salida de consola y pruebas. El cruce descriptivo se ejecutó con archivos recibidos; módulo integrado y suite local pendientes. No seleccionar candidato como fuente activa.

## Plan aprobado, etapas restantes

1. B07: cotejar tabla primaria Macusani con 20 muestras combinadas, cinco excluidas y nueve extremos. Revisar LOI, base analítica, Fe, material, técnica Li y censura. Si procede recuperación, crear versión separada, QC trazable, sin alterar congelado.
2. B08: inventariar fuentes independientes de roca total en dominios enriquecidos, distinguir nuevos registros de duplicados GEOROC/Mamani; licencia, métodos, grupos por publicación y depósito, cobertura química, aceptación previa al entrenamiento.
3. B09: ablaciones controladas, primera solo metadatos con mismas filas/particiones y parámetros; luego QC certificado, ponderación de grupos/cola, transformaciones, coordenadas y regularización. Señal de soporte químico calibrada exclusivamente en TRAIN, no probabilidad ni exclusión automática de TEST.
4. Presupuesto diferenciado y parada adaptativa por mejora interna y coste, límites predeclarados. RF/HGB prioritarios, CatBoost conservado con coste revisado, Ridge experimental separado. No seleccionar en TEST exterior ni relajar guardas.
5. B10: nueva identidad de campaña y autorización de ejecución; fase 7 solo con candidato elegible y evaluación independiente. No promoción automática.
6. A03/A04/A06/A07/A11/A14: completar configuración general, recursos, dependencias y consumidores; M2, merge, empaquetado final aplazados. No subir datos del usuario a GitHub.
