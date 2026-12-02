# Reporting

## 1. Responsabilidad

Reporting convierte resultados científicos preparados en documentos, figuras, tablas y vistas de consulta. No es propietario de los estimadores ni de la decisión científica. Recibe un contexto de evidencia y conserva la relación entre los valores calculados, sus identidades y su representación visual.

La separación del cálculo y la presentación permite corregir un diseño o reconstruir un PDF sin repetir una predicción, entrenamiento o adquisición. Las métricas y valores científicos no se modifican para acomodar una página.

## 2. Organización interna

```text
reporting/
├── context.py
├── service.py
├── document/
├── exports/
├── figures/
├── rendering/
└── sections/
    ├── cases/
    └── selection/
```

| Área | Responsabilidad |
|---|---|
| service.py | Preparar contexto de reporte desde evidencia suministrada y delegar escritura. |
| context.py | Contrato ReportContext. |
| document | Portada, índices, numeración, estructura, referencias y composición. |
| sections | Bloques de contenido de resultados y evidencia. |
| figures | Representaciones de valores ya calculados, mapas y previews. |
| rendering | Tipografía, primitives, formato, paginación y escritura PDF. |
| exports | Reconstrucción PDF, workbook y dashboard. |

## 3. Flujo de generación

```mermaid
flowchart TD
    A[Frames, métricas y manifiestos] --> B[Preparación de contexto científico]
    B --> C[ReportContext]
    B --> D[Figuras y previews]
    C --> E[Composición de secciones]
    D --> E
    E --> F[Portada, índice, numeración]
    F --> G[Renderizado temporal]
    G --> H{Documento completo}
    H -->|Sí| I[Publicación atómica]
    H -->|No| J[Error y limpieza del temporal]
```

El servicio prepara la estructura de evidencia. Los cálculos compartidos de selección, aplicabilidad y estadística residen en Core/scientific e información de análisis en Prediction. El contexto incluye entradas, identidades de modelos, predicciones, métricas, tablas, interpretación y rutas de figuras. El renderizador consume el contexto; no carga modelos ni vuelve a inferir.

## 4. Composición documental

| Archivo | Función |
|---|---|
| document/cover.py | Marca gráfica y composición independiente de portada. |
| document/contents.py | Índices automáticos, jerarquía y agrupación. |
| document/numbering.py | Numeradores independientes de secciones. |
| document/evidence_pagination.py | Mantener apertura de evidencia y primer bloque compacto. |
| document/structure.py | Composición académica, encabezados, introducciones y bloques. |
| document/predictive.py | Secuencia vigente del entregable predictivo. |
| document/references.py | Referencias APA 7 desde identidades registradas. |
| document/source_catalog.py | Catálogo de fuentes verificadas y componentes bibliográficos. |

### 4.1. Orden del PDF predictivo vigente

El documento vigente se construye con `build_predictive_document`. La política utiliza evidencia de inferencia; los builders técnicos de entrenamiento y selección no se incorporan automáticamente al entregable.

| Bloque | Contenido |
|---|---|
| Portada | Identidad gráfica y título del documento. |
| Índices | Navegación jerárquica generada durante construcción. |
| Apertura | Contexto de casos y resultados disponibles. |
| Decisión integrada | Resumen y detalle de la priorización relativa. |
| Análisis espacial | Mapas y distribución de predicciones, según evidencia. |
| Concordancia y divergencias | Asociaciones entre concentración y score. |
| Comprobación retrospectiva | Métricas con verdad observada cuando existe. |
| Perfiles por caso | Predicciones, aplicabilidad y evidencia particular. |
| Conclusiones y notas | Interpretación, limitaciones y procedencia técnica. |
| Referencias | Fuentes realmente identificadas en el contexto. |

Los bloques no equivalen necesariamente a una página fija cada uno. La paginación depende de la longitud de evidencia. La comprobación retrospectiva no debe aparecer como validación independiente por su posición dentro del informe.

### 4.2. Secciones

`sections/opening.py` y `decision.py` representan apertura y decisión calculada. `spatial.py` representa distribución y contexto espacial. `integrated_summary.py` construye párrafos a partir de evidencia; `figures.py` selecciona figuras de asociación o retrospectivas. `cases/predictive_cards.py` compone casos; `predictive_notes.py` presenta conclusiones y procedencia.

`overview.py`, `performance.py`, `performance_concordance.py`, `notes.py`, `cases/cases.py` y `selection/` conservan builders de evidencia técnica y selección. Distinguir disponibilidad del builder de inclusión en el PDF predictivo actual. No añadir anexos de entrenamiento a cada entrega sin una política de composición explícita.

## 5. Diseño visual y paginación

| Componente | Contrato |
|---|---|
| rendering/fonts.py | Resolver y registrar Times New Roman; no sustituir silenciosamente la familia. |
| rendering/styles.py | Estilos compartidos de cuerpo, títulos, subtítulos, captions y referencias. |
| rendering/primitives.py | Párrafos y tablas con comportamiento de composición. |
| rendering/formatting.py | Representación de números, fracciones e intervalos. |
| rendering/pagination.py | AcademicDocument, navegación y control de páginas. |
| rendering/pdf.py | Escritura PDF atómica y tratamiento de errores. |

El cuerpo utiliza Times New Roman de 12 puntos, leading de 18 puntos y alineación justificada. Los encabezados comparten jerarquía y estilo; las captions usan 9 puntos y leading 13,5. El formato A4 y pie de página centrado permiten una presentación académica uniforme; la portada no muestra numeración en el pie.

Los bloques demasiado grandes no deben impedir el salto de página. El compositor separa párrafos y evidencia compacta, evita aperturas huérfanas y conserva la relación título/tabla o título/figura cuando corresponde. La numeración de secciones y figuras no se introduce como texto arbitrario en cada builder.

El índice se genera mediante multiBuild. Se utiliza un archivo temporal único, se reemplaza el destino al terminar correctamente y se elimina el temporal ante fallo. La inspección PDF de estructura pertenece a Tools y no equivale a revisión visual.

## 6. Figuras

| Archivo | Función |
|---|---|
| figures/charts.py | Figuras integradas de predicciones y asociaciones. |
| figures/chart_guides.py | Guías visuales y referencias rotuladas. |
| figures/maps.py | Distribución de muestras, resultados y mapas espaciales. |
| figures/satellite.py | Previsualización de entradas satelitales. |
| figures/decision_previews.py | Preparación gráfica de casos de decisión antes del renderizado. |
| figures/eda_figure_snapshot.py | Copia verificada de figuras descriptivas cuando son requeridas. |
| figures/eda_profiles.py | Histogramas, faltantes, correlación y localización desde perfiles calculados. |

La figura no calcula una nueva decisión de selección. Los colores, leyendas y unidades deben corresponder a los resultados registrados. Las advertencias no se ocultan al generar vistas atractivas. El modo de demostración predictiva no copia necesariamente todos los gráficos de investigación o EDA; conserva los requeridos por la composición.

## 7. Excel y dashboard

`exports/workbook.py` genera vistas tabulares de evidencia integrada. Results/atomic_exports y excel_exporter proporcionan escritura y exportación común; la organización temática conserva fuentes y hashes. No convertir una tabla técnica en un Excel de una sola columna ni mezclar hojas con esquemas incompatibles.

`exports/dashboard.py` representa resultados de competencia y evaluación. Las rutas de figuras, tablas y workbooks se resuelven desde la ejecución. El dashboard no es un registro de selección activo ni una fuente independiente de métricas.

## 8. Reconstrucción de un PDF existente

`exports/rebuild_pdf.py` resuelve la identidad del run. Results/integrated_view verifica los manifiestos de ambos modelos y materializa una vista temporal si las evidencias están distribuidas físicamente. Se comprueban los hashes de las fuentes del reporte y se leen predicciones, diagnósticos, tablas y figuras registradas.

El nuevo PDF se genera sin cargar estimadores, ajustar modelos o adquirir imágenes. Se actualiza el archivo y su identidad de manifiesto; si falla la actualización, se restaura el PDF anterior cuando existe. Las figuras no se reemplazan por resultados de otra ejecución. Los manifiestos antiguos se interpretan conforme a su esquema.

## 9. Marca y recursos

La portada utiliza `docs/assets/lithiumscope.svg` como fuente canónica en checkout y la copia interna generada durante build para instalaciones. No se mantiene una segunda copia editable bajo reporting. Los recursos gráficos son la excepción explícita a la documentación exclusivamente Markdown.

## 10. Verificación

| Criterios | Contrato |
|---|---|
| ARQ-042 y ARQ-043 | Reporting independiente de Prediction, especializado en presentación. |
| ARQ-047 | Cálculos científicos fuera del renderizador. |
| ARQ-049/050 | Compatibilidad de entregables y separación de formatos de exportación. |

Las pruebas de reporting, PDF, contratos de fronteras y entrega verifican composición, fuente gráfica, tipografía, estructura, índices, regeneración y atomicidad. La integridad del PDF no certifica desempeño científico ni sustituye una revisión visual de una ejecución concreta.
