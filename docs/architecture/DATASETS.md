# Datasets

## 1. Responsabilidad

Datasets administra la lectura, adaptación, armonización, procedencia y disponibilidad de fuentes. Es independiente de los estimadores y de las políticas específicas de preparación de M1 y M2. El proveedor de adquisición obtiene los bytes; Datasets determina su estructura, identidad y condiciones de admisión; cada modelo construye su población científica.

Esta separación permite incorporar una fuente candidata sin descargar nuevamente las fuentes operativas, sin modificar una cohorte congelada y sin iniciar entrenamiento.

## 2. Organización interna

```text
datasets/
├── adapters/
│   ├── georoc/
│   └── spectral/
├── harmonization/
├── management/
│   └── sources/
├── provenance/
├── readers/
└── validation/
```

| Área | Función |
|---|---|
| readers | Lectura de archivos originales y descripción del contrato físico. |
| adapters | Traducción del esquema y semántica del proveedor. |
| harmonization | Conciliación de nombres, coordenadas, identidad y observaciones. |
| validation | Controles de archivos, química, posición, tabla y proveedor. |
| management | Registro, estado y resolución de fuentes y snapshots. |
| provenance | Identidad de observaciones, manifiestos y publicación verificable. |

## 3. Flujo de una fuente

```mermaid
flowchart TD
    A[Archivo original] --> B[Lectura estricta]
    B --> C[Adaptador registrado]
    C --> D[Armonización]
    D --> E[Validación y procedencia]
    E --> F{Política de admisión}
    F -->|Investigación| G[Snapshot candidato]
    F -->|Autorizada| H[Fuente de entrenamiento]
    F -->|Incompatible| I[Diagnóstico y bloqueo]
```

El registro de adaptación no certifica que una observación sea apta para entrenamiento o independiente de fuentes previamente utilizadas. Los cambios deben quedar registrados a nivel de fila y fuente. Se preservan los originales y se evita sobrescribir resultados sellados.

## 4. Lectura y formatos

| Módulo | Responsabilidad |
|---|---|
| readers/tabular.py | Interfaz común load_data; identifica lector y metadata. |
| readers/csv_reader.py | Detección de codificación, ancho de filas y delimitador. |
| readers/excel_reader.py | Selección de hoja y validación de encabezados. |
| readers/georoc_raw_reader.py | Lectura específica de exportaciones GEOROC. |
| readers/imagery.py | Lectura de arrays multibanda sin extracción científica. |

Los contratos rechazan o diagnostican encabezados ambiguos, estructura incorrecta, formatos no admitidos y errores de codificación. No aplicar heurísticas que alteren el significado de una columna química. Las excepciones históricas requieren un origen identificado y una justificación reproducible, no una relajación general del lector.

## 5. Adaptadores

### 5.1. GEOROC

| Módulo | Función |
|---|---|
| adapter.py | Interfaz de adaptación y frame armonizado. |
| schema.py | Mapeo de columnas, aliases y acuerdo de valores equivalentes. |
| normalization.py | Normalización de nombres y tokens. |
| material.py | Clasificación de material, filtros y etiquetas canónicas. |
| chemistry.py | Conversión analítica, censura y totales de óxidos. |
| metadata.py | Etiquetas de roca conservadoras y procedencia reportada. |
| dataverse.py | Lectura de campos de candidatos publicados. |
| row_selection.py | Reglas de admisión numérica, espacial y densidad de predictores. |
| transformation.py | Orden de transformación de un chunk armonizado. |
| ingestion.py | Ingesta de archivos con resultado identificado. |
| postprocessing.py | Procesamiento de exportaciones de consulta. |
| research_view.py | Contabilidad sin pérdida de campos auxiliares y bibliografía. |

Los mecanismos de consulta web, descarga y checkpoints del proveedor permanecen en Tools. Los módulos de normalización y material no se duplican allí.

### 5.2. Otras fuentes

`adapters/mamani09.py` adapta el mirror registrado sin certificar equivalencia con un original oficial no disponible. `adapters/sentinel2.py` comprueba el parche como fuente, no extrae features ni ajusta imágenes. `adapters/spectral/` implementa lectura de archivos espectrales, ejes de longitud de onda, respuesta ponderada y adaptadores Fregeneda/Almendra y GREENPEG. No se extrapolan espectros fuera del soporte declarado ni se afirma que una biblioteca espectral sea una cohorte independiente.

`adapters/registry.py` selecciona el adaptador mediante una clave registrada, sin adquirir implícitamente datos. `contracts.py` distingue resultado de adaptación y admisión posterior.

## 6. Armonización

| Módulo | Contrato |
|---|---|
| coordinates.py | Canonicalizar coordenadas compatibles. |
| observations.py | Conciliar identidad y réplicas sin pérdida de procedencia. |
| deduplication.py | Detectar duplicados conservadoramente y registrar evidencia. |
| merging.py | Concatenar y combinar fuentes armonizadas. |

Dos registros con coordenadas similares pueden representar distintas mediciones; dos nombres idénticos en publicaciones diferentes no son automáticamente la misma muestra. Se distingue identidad de procedencia, equivalencia física y réplica analítica. Un conflicto se registra y se trata según política, en lugar de fusionar ciegamente.

## 7. Validación

La validación de fuente es anterior a la preparación específica del modelo.

| Área | Control |
|---|---|
| validation/files.py | Existencia, contenido no vacío e integridad. |
| validation/contracts.py | QualityPolicy y políticas explícitas de candidato. |
| validation/chemistry/ | Tokens analíticos, concentración, composición, balance, overlays revisados y geoquímica externa. |
| validation/spatial/ | Coordenadas, aliases, consistencia y evidencia espacial. |
| validation/tabular/ | Faltantes y contratos de tablas. |
| validation/georoc/ | Salud de exportaciones y esquema del proveedor. |

El parser analítico conserva el significado de censura antes de la coerción numérica. Las comprobaciones de composición no constituyen una política automática de exclusión universal; el modelo aplica sus reglas específicas. La validación externa exige identidad y procedencia verificable; una fila sintética no sirve como ground truth.

## 8. Gestión y resolución

| Módulo | Función |
|---|---|
| management/registry.py | DatasetSpec, claves y datasets requeridos por modelo. |
| management/status.py | Estado de disponibilidad. |
| management/snapshots.py | Identidad de transformación, verificación y materialización de snapshots. |
| management/candidates.py / candidate_paths.py | Candidatos de investigación, con rutas separadas. |
| management/sources/local.py | Resolver fuente operativa local sin reconstrucción. |
| management/sources/model_1.py / model_1_assembly.py | Verificar origen y ensamblar datos M1 con evidencia. |
| management/sources/model_2.py / model_2_paths.py | Contratos congelado/expandido y resolución portable de imágenes. |
| management/sources/diagnostic.py | Resolución diagnóstica con autorización inyectada de adquisición. |
| management/sources/research.py | Registro de fuentes de investigación. |
| management/sources/georoc_metadata_candidate.py | Candidato de metadatos conservando observaciones congeladas. |

Un snapshot candidato se identifica por las fuentes, revisión de implementación, política y hash de datos. No reemplaza la fuente configurada. Las rutas históricas de imágenes solo se resuelven mediante referencias reconocidas; no se elige otro archivo por coincidencia de nombre.

## 9. Procedencia y publicación

`provenance/identity.py` crea identidades de observaciones. `manifest.py` conserva esquema y hash de fuente; `linked_files.py` registra archivos asociados y sus identidades ordenadas. `comparison.py` permite comparar versiones de candidatos; `ingestion_audit.py` serializa evidencia de ingesta; `publication.py` publica datos y manifiesto desde staging con recuperación ante errores ordinarios.

Un manifest es una descripción verificable del dato, no una licencia para usarlo fuera del ámbito autorizado. El origen, transformación y política deben poder reconstruirse antes de declarar una nueva fuente como equivalente.

## 10. Fronteras y verificación

Datasets no debe implementar selección de features aprendida, calibración, evaluación de estimadores ni promoción. Los adaptadores son consumidores de datos adquiridos, no clientes web duplicados. Los controles generales se reutilizan desde los modelos sin que Datasets importe sus detalles internos.

ARQ-053 a ARQ-058 establecen gestión, lectura, adaptación y separación de adquisición; ARQ-008 y ARQ-023 identifican la adquisición externa como responsabilidad diferenciada. Los contratos de datos también sustentan diagnósticos M1-01 a M1-09 y M2 de origen, imágenes y población. Las pruebas de readers, adapters, validación, integración y portabilidad deben conservar la semántica de datos, no solo verificar que un archivo puede abrirse.
