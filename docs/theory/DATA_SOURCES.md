# Fuentes, procedencia y representatividad

## 1. Admisibilidad científica

La disponibilidad pública de una tabla no establece su aptitud para aprendizaje supervisado. Una fuente debe responder a la unidad de observación, material, analito, método, ámbito geológico y contexto espacial del problema. El número de registros descargados, armonizados, elegibles, admitidos y evaluados son denominadores diferentes.

| Nivel | Evidencia requerida |
|---|---|
| Original identificado | Publicación, versión, archivo, licencia y hash. |
| Armonizado | Mapeo documentado de columnas, unidades y categorías. |
| Elegible | Material, objetivo, cobertura y condiciones compatibles. |
| Admitido | Decisión explícita y población con linaje. |
| Independiente | Fuentes y sitios no expuestos, con revisión y custodia. |

Un hash acredita igualdad de bytes, no calidad científica. Un DOI identifica un objeto publicado, no una muestra individual. La procedencia debe resolverse hasta el nivel posible de observación.

## 2. Geoquímica, compilaciones y transferencia

Una compilación federada reúne trabajos heterogéneos. Una misma medición puede aparecer en varias distribuciones; el DOI del compilador no reemplaza las referencias de origen. La autoridad regional de una fuente no prueba equivalencia entre mirrors o independencia. Las diferencias de material, método, unidades, química, contexto geológico y localización deben examinarse antes de armonizar.

No confundir una fase mineral separada con roca total. El hierro total y las especies parciales requieren una convención explícita; no se suman indiscriminadamente. El criterio de calidad del proveedor no necesariamente equivale al local. La proximidad de coordenadas o igualdad de nombre es una alerta de identidad, no una prueba.

El aumento de registros puede agregar réplicas o regiones fuera del soporte. Una fuente con muchas mediciones de Li bajo no necesariamente resuelve escasez en la cola. La transferencia debe evaluarse sobre casos comunes, sin modificar TEST ni optimizar después de observarlo. Una publicación excluida de entrenamiento puede conservar valor como contexto científico.

## 3. Etiquetas geoquímicas e imágenes

M2 necesita simultáneamente Li observado con localización admisible y una escena/parche compatible. La etiqueta conserva incertidumbre de método y asociación espacial; Sentinel-2 no mide Li. Una consulta de catálogo exitosa no garantiza calidad local.

| Dimensión | Evidencia |
|---|---|
| Escena | ID, fecha y colección |
| Geometría | Coordenadas, CRS, resolución y ventana |
| Bandas | Orden, escala/offset y representación |
| Calidad | Nodata, SCL, cobertura y criterios de admisión |
| Identidad | Hashes de archivos y sidecars |

No sustituir un parche por otro sin registrar cambio de observación. Dos escenas de la misma posición pueden diferir por estación, humedad, vegetación y condiciones atmosféricas. Un piloto no es una muestra admitida; una escena vinculada a roca de subsuelo no demuestra representatividad superficial.

## 4. Bibliotecas espectrales y demostración

Un espectro de laboratorio no reproduce automáticamente un píxel satelital. Simular respuesta de banda requiere longitud de onda, unidad, función de respuesta y soporte; no extrapolar fuera del rango medido. Los adaptadores y el registro de una biblioteca no prueban incorporación al entrenamiento.

Los casos de demostración conocidos son apropiados para comprobación retrospectiva y regresión del software, no para estimar desempeño ciego. El Li observado se conserva para evaluar, no como predictor.

## 5. Independencia y representatividad

El inventario de exposición incluye fuentes consultadas en EDA, búsquedas, comparaciones y demostración, aunque no hayan aportado filas a un fit. Los DOI auxiliares registrados y sus coincidencias no prueban identidad de muestra. Una etiqueta nueva o separación nominal no garantiza independencia. La custodia prospectiva exige revisión documental y compromiso de etiquetas antes de inferencia.

Las decisiones concretas de admisión, exclusión, calidad, cobertura, experimentos y cierre, junto con hashes y estadísticas por fuente, se consolidan en el catálogo docs/datasets/DATASETS.md y sus fichas. La teoría conserva aquí los fundamentos generales; la evidencia específica no se elimina, se desarrolla en su documento de dataset. Las referencias originales se conservan también en la bibliografía científica general.
