# Variables de entrada y salida

El contrato efectivo está en el esquema y metadatos del artefacto activo. Esta guía describe familias de campos, no impone a todo release la misma lista.

## M1

| Entrada | Ejemplos |
|---|---|
| Objetivo de entrenamiento (ppm) | Li_icpms; opcional en inferencia, nunca predictor. |
| Óxidos mayores | SiO2, TiO2, Al2O3, Fe2O3, MnO, MgO, CaO, Na2O, K2O, P2O5. |
| Trazas | Th_icpms, U_icpms, Rb_icpms, Cs_icpms, Nb_icpms, Ta_icpms, Pb_icpms, Ba_icpms, Sr_icpms, Zr_icpms, V_icpms, Hf_icpms. |
| Contexto | Longitude/Latitude, Age (Ma), Geologycal_age, Sample_type, Rock_type, Arc, Domain, cuando proceda. |
| Control | Suma de óxidos, método, unidades y procedencia; no necesariamente features. |

La preparación genera características derivadas según el contrato del artefacto; no entregarlas manualmente si el pipeline las calcula. CSV/XLS/XLSX admitidos según lector. Las columnas faltantes generan diagnóstico y pueden limitar aplicabilidad.

Salidas: Li_icpms_predicted (ppm), cotas empíricas Li_icpms_interval_low_q90 y Li_icpms_interval_high_q90 cuando existen, fracción fuera del rango de entrenamiento, advertencia de aplicabilidad y diagnóstico con identidad, columnas, hash de entrada/modelo. Una transformación interna del objetivo se invierte antes de reportar ppm.

## M2

El manifest de entrenamiento vincula Li_icpms y image_path con identidad de sitio, grupos, coordenadas, escena, QA y procedencia. Li define la referencia binaria, no una feature. GeoTIFF/TIFF o NPY deben satisfacer el orden, número de bandas y contrato espectral real; el esquema histórico usa red, green, blue, nir, swir16 y swir22, otros artefactos requieren red-edge y eventualmente coordenadas verificadas.

Salidas: prospectivity_score, priority, operating_positive y operating_threshold cuando corresponden, algoritmo y diagnóstico de aplicabilidad. El umbral operativo y la prioridad visual no son lo mismo. El score no es concentración ni probabilidad de yacimiento. En una fusión espacial conservar los componentes y las advertencias de distancia.

## Integración

case_id único y compartido; Li observado opcional exclusivamente para evaluación. Salidas conjuntas: tablas de predicción, correlaciones, concordancia, selección relativa, interpretación, PDF, Excel y manifiesto. No inventar mediciones ni sustituir datos externos ausentes.

[Datos y características](../theory/DATA_AND_FEATURES.md) · [Uso](USAGE.md).
