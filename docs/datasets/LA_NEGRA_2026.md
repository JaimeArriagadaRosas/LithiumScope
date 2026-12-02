# La Negra 2026 - roca y suelo

**Estado:** evaluado para M2, excluido por digestión parcial; originales no localizados en el clon revisado.

## Identidad y alcance

Lam-Esquenazi et al. (2026), La Negra, https://doi.org/10.6084/m9.figshare.32181333, CC BY 4.0 según registro de adquisición. Se revisaron roca de afloramiento, suelo y duplicados de QC. Se reportaron 62 analitos por muestra, Li en ppm y AR-ICP-MS (digestión parcial con agua regia). No equivale automáticamente a concentración total de roca.

| Archivo histórico | Registros | Interpretación |
|---|---:|---|
| samples_rock.csv | 7 | Cinco sitios de roca |
| samples_soil.csv | 101 | Suelo, matriz diferente |
| samples_soil_duplicates.csv | 15 | QC de suelo, no sitios adicionales |

El registro histórico indica R² aproximado de 0,78 para Li en duplicados de suelo; no atribuir esa precisión al modelo ni a roca total.

## Evaluación y decisión

Los cinco sitios de roca estaban a más de 5 km del manifiesto 783, pero todos bajo 21–22 ppm; no aportan positivos ni prueba AUC de ambas clases. La distancia no garantiza independencia. La revisión de diciembre bloqueó el intento de localizar el CSV directo y la preparación registró excluded_partial_digest. No se mezclaron suelo, réplicas ni roca parcialmente digerida con M2. Cero nuevas etiquetas aprobadas.

El material original se guardó históricamente fuera del repositorio. No se recalcularon estadísticas de las 62 variables sin los archivos; se conserva la evidencia de su evaluación.
## Comparación geográfica recuperada

Se compararon las **cinco ubicaciones distintas** de roca Figshare contra las 783 filas del manifiesto actual (`vnext_expanded/training_manifest.csv`) mediante distancia Haversine al vecino de entrenamiento más cercano:

| Sitio | Réplicas | Li promedio, ppm (AR-ICP-MS) | Vecino M2 más cercano |
|---|---:|---:|---:|
| GT-TO-03-01 | 2 | 13,30 | 42,135 km |
| GT-TO-04-01 | 1 | 17,10 | 46,357 km |
| JL-TA-03-01 | 1 | 19,50 | 116,967 km |
| PD-AN-01-03 | 2 | 17,25 | 147,281 km |
| PI-AN-02-13 | 1 | 8,20 | 21,399 km |

Los cinco sitios superan una distancia de 5 km, pero esto **no prueba** que se hayan obtenido mediante una publicación o campaña independiente de todas las fuentes históricas, ni que las mediciones tengan el mismo significado químico. Las réplicas no constituyen muestras espacialmente independientes. Los cinco valores de Li se sitúan por debajo de los umbrales q75 históricos (~21–22 ppm), de modo que **no aportan positivos** bajo esos umbrales; tampoco sirven por sí solos como test AUC (se necesitan ambas clases).

Procedencia: [M2_CAMPANA_DATOS_EXTERNOS_20261112.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_CAMPANA_DATOS_EXTERNOS_20261112.md). Las rutas del registro son históricas.

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/source_decisions.json | Presente |
| data/raw/model_2/research/la_negra_2026/candidates.csv | No localizada en esta ruta |

## Registros históricos recuperados

- [M2_CAMPANA_DATOS_EXTERNOS_20261112.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_CAMPANA_DATOS_EXTERNOS_20261112.md)
- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
