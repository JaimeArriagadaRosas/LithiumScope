# Datos y características — síntesis de consulta

Este documento conserva la ruta utilizada por el índice general histórico. La exposición científica completa se ha separado por responsabilidad para evitar mezclar procedencia, diagnóstico, tratamiento y extracción de características.

| Dimensión | M1 | M2 |
|---|---|---|
| Observación | Muestra geoquímica | Parche asociado a un sitio |
| Fuente histórica | Mamani09 y GEOROC | Sentinel-2 y Li de referencia |
| Objetivo | Li continuo en ppm | Clase según corte geoquímico |
| Características | Óxidos, trazas, contexto y relaciones derivadas | Estadísticas, texturas, índices multibanda y red-edge |
| Candidato final | 3.028 filas de dominio 6–43 ppm, 33 predictores | 759 filas, 755 elegibles TRAIN, 170 descriptores y coordenadas para fusión |
| Restricción | Sin Li observado como predictor | Sin Li observado ni predicción M1 como predictor |

La procedencia determina qué representa una observación; el EDA describe su distribución y sus limitaciones; el tratamiento controla la elegibilidad y las transformaciones; la ingeniería de características define las expresiones matemáticas. Los parámetros aprendidos se ajustan únicamente en TRAIN. La validación y la inferencia conservan los contratos del artefacto correspondiente.

Los capítulos DATA_SOURCES, EDA, DATA_TREATMENT y FEATURE_ENGINEERING contienen el desarrollo especializado. THEORY es el índice único de navegación de la carpeta. Se conserva este archivo para no romper la ruta anterior mientras se mantiene el README general fuera del alcance de la intervención.
