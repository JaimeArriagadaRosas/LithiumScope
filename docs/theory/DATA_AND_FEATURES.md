# Datos, representatividad y características

## Fuentes y admisión

La referencia geoquímica histórica incluye la compilación Mamani, Wörner y Sempere y fuentes GEOROC; se revisaron nuevas publicaciones y compilaciones para ampliar el dominio y contrastar procedencia. Un registro descargado no constituye una muestra admitida: se exige identificación, método analítico, unidades, material, coordenadas, consistencia y compatibilidad con la pregunta científica. El solapamiento por nombre, publicación o ubicación se examina antes de evaluar independencia.

M1 emplea registros tabulares de roca y geoquímica. En la campaña ordinaria del 30/11 se prepararon 3.263 filas a partir de 4.765 originales; 33 predictores. La selección final académica usa 3.028 muestras dentro de 6–43 ppm. Estos recuentos identifican ejecuciones históricas, no tamaños obligatorios para todas las entradas.

M2 relaciona observaciones geoquímicas con imágenes Sentinel-2. Se preserva el protocolo de 706 muestras históricas para comparaciones; la ampliación, QA y preparación dirigida produjeron la cohorte de 759 filas de la competencia del 01/12, con 755 elegibles TRAIN y 81 grupos. Cohorte, máscaras, etiquetas y folds se identifican por manifiesto. No asumir que cada observación representa un sitio independiente.

## Preparación y calidad

- Límites de detección y censura analítica requieren reglas explícitas; no reemplazar indiscriminadamente por cero. Distinguir dato ausente y valor medido.
- La normalización de categorías, coordenadas y nombres conserva los originales y deja trazabilidad. Coordenadas repetidas no equivalen automáticamente a duplicados analíticos.
- Examinar suma geoquímica, material, conflictos de identidad, litología, fuentes, rangos y cobertura; no excluir muestras por el error obtenido en TEST.
- Las variables M1 incluyen óxidos mayores, trazas, categorías, coordenadas/edad cuando procede y relaciones derivadas. Li observado es objetivo, no predictor.
- M2 conserva escala de reflectancia entre parches, controla cobertura, nubes, sombras, nodata y coincidencia de fecha/ubicación. Los estadísticos por banda e índices/ratios describen superficie. Las representaciones de 126, 170 y 164 descriptores corresponden a multibanda, multibanda más red-edge y su versión sin seis redundancias; el filtrado dentro de TRAIN puede modificar el número efectivo.

Los cambios de fuentes, esquema, transformación o partición invalidan cachés incompatibles. Las variantes que no aportaron evidencia suficiente se mantienen como antecedentes recuperables, no como fuentes operativas obligatorias.

## Independencia

GEOROC, SERNAGEOMIN y otras fuentes potenciales deben ser evaluadas por procedencia y sitio, no por tamaño del corpus. Las campañas de validación GEOROC no certificaron etiquetas externas independientes. No reutilizar publicaciones, sitios ni muestras ya expuestos como validación ciega. Las dos referencias Zenodo históricas registradas son [10.5281/zenodo.4575375](https://doi.org/10.5281/zenodo.4575375) y [10.5281/zenodo.6518319](https://doi.org/10.5281/zenodo.6518319); la presencia del DOI en una lista no demuestra solapamiento de una muestra.

[Contratos de entrada y salida](../operations/INPUT_OUTPUT_VARIABLES.md).

## Evidencia de origen

- [Inventario histórico de datos y características](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATASETS_AND_FEATURES.md)
- [Fuentes M1 y decisión de cierre](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md)
- [Selección y reducción M1](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_SELECCION_REDUCCION_DATOS_20261129.md)
- [Preparación y evaluación M2](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
- [Auditoría de independencia GEOROC](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md)
