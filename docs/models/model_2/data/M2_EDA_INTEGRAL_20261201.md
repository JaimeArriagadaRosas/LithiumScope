# M2 — EDA integral y fuentes espectrales (01/12/2026)

Rama feat/m2-targeted-data-refinement, derivada del cierre científico M1 bd91e7a. Etapa 1 aprobada, pendiente de ejecución local. Menú 5 > 1 > 2. Sin entrenamiento, admisión, cambio de release o cambio de M1. Siguientes etapas: tratamiento, entrenamiento, diagnóstico y fine-tuning, solo tras revisar la evidencia.

## Cohorte canónica

706 históricos / 66 grupos, 170 predictores (126 + 44), QA95 solo TRAIN. Preservar todos los TEST y verificar fuentes con el flujo canónico. Diagnóstico de distribución Li por grupo/fuente/región/escena, sensibilidad de cortes descriptivos (incluye 21,6 ppm histórico), clases por fold, identidad de parche y firma de predictores, QA por banda, recuperación potencial, separación univariante SOLO TRAIN y redundancia Spearman. Distancias nominales y sensibilidad a buffers sin aplicar exclusiones. No tratar 6–43 ppm M1 como dominio M2. El clasificador espectral no recibe química, metadatos de fuente ni Li como predictor.

## Fuentes nuevas, no solo M1

- Sarchi et al., Puna 2023, DOI 10.1594/PANGAEA.954626: tabla pública con coordenadas, material y Li µg/g. Descarga única acotada a 1 MB si no existe copia local; conservar original y hash. La tabla incluye salmueras, aguas, sales, sedimentos y roca superficial; filtrar por material. No certificar precisión GPS, método de digestión ni exposición de roca solo por etiqueta superficial.
- Gard et al. 2019, DOI 10.5281/zenodo.2592822: compilación global de roca total; requiere subset andino, unión de claves y bibliografía, descartar solapamiento con GEOROC/Mamani. No descargar cientos de MB automáticamente.
- McGee et al. 2025, DOI 10.60520/IEDA/113990: geoquímica volcánica Carrán–Los Venados, sur de Chile; presencia de Li por muestra, GPS, metodología y cobertura vegetal pendientes de verificación. Transferencia geológica/climática explícita.
- La Negra (10.6084/m9.figshare.32181333), cinco sitios de roca, digestión parcial; revisar equivalencia, no usar suelos.
- GEOROC 77 provisional, combinado M1 y seis fuentes M1 conocidas: no contar como independientes; revisar sitio, bibliografía y representatividad.

El inventario lee automáticamente el combinado M1 y manifiesto expandido si disponibles; otros originales requieren una tabla normalizada local en data/raw/model_2/research/<source_key>/candidates.csv. Campos: sample_id, li_ppm, latitude, longitude, material, method, publication, coordinate_accuracy_m, surface_evidence, image_path (opcional). La falta de originales se registra como faltante; no se declara perfil completo. El EDA de fuentes conserva cada fila, marca incompatibles y no admite ninguna. El envelope geográfico histórico es un primer cribado, no el dominio geológico completo. Se registran distancia a sitio y a 5 km, concentraciones fuera del rango histórico y procedencia pendiente. Un sitio a menos de 100 m se marca para revisión, no se declara duplicado automáticamente.

STAC Earth Search Sentinel-2 L2A: consulta acotada a 8 celdas distintas, hasta 20 escenas por consulta, misma configuración temporal y nubosidad; comprueba presencia de diez bandas + SCL. Guarda recibos de metadatos, no descarga píxeles ni certifica QA. No disponibilidad en búsqueda acotada no implica ausencia de imágenes. En tratamiento posterior verificar parche 640 m, 32x32, escena/fecha, máscaras SCL, reflectancia, exposición, vegetación, precisión y licencia; adquirir solo candidatos aprobados con representación comparable. No usar datos de subsuelo/agua como etiquetas de roca.

## Salidas

EDA canónico: tablas target_strata, target_bands, label_sensitivity, sample_identity, identity_conflicts, outer_class_support, qa_sensitivity, patch_recovery_review, spectral_high_correlation, outer_train_feature_separation, spatial_buffer_sensitivity, tablas y figuras existentes, diagnosis.json, manifest.json y Excel. Fuentes: source_inventory.csv, candidate_sites.csv, perfiles por fuente, candidate_scene_screen.csv, manifest.json, Excel. Estados completos/parciales/bloqueados, hashes y cero fits. El manifiesto de fuentes puede estar completo como archivo pero indicar fuentes faltantes. Diagnóstico no es admisión ni tratamiento; validar los resultados locales antes de modificar datos.
