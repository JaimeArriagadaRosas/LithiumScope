# Gard Whole Rock 2019 - compilación global

**Estado:** originales adquiridos; revisión de esquema local, sin admisión.

## Identidad y composición

Gard, Hasterok y Halpin (2019), *Global whole-rock geochemical database compilation*, https://doi.org/10.5194/essd-11-1553-2019. Distribución https://doi.org/10.5281/zenodo.2592822; versión 1.1.0 https://doi.org/10.5281/zenodo.3359791. La compilación global incluye GEOROC; no es una fuente independiente por cambiar de editor.

Los originales sample.csv y trace.csv se relacionan por sample.trace_id → trace.trace_id. El primero conserva identidad, coordenadas, precisión, datum, profundidad, material, litología y claves a otras tablas. El segundo contiene trazas en ppm, incluido li_ppm. Los mayores completos y tabla bibliográfica no están en este par de archivos. No reconstruir química de óxidos desde elementos sin verificar base.

## Evaluación histórica

Inventario M2 bloqueado inicialmente por esquema no reconocido; preparación final local_schema_review_only por error de decodificación UTF-8 (byte 0x81). No se verificó un subset independiente ni se admitieron etiquetas. No se afirma incompatibilidad universal.

## Revisión descriptiva actual

Se leen claves y coordenadas con latin-1 como mecanismo de lectura de bytes, no como certificación de codificación editorial. Se calcula el cruce de claves de trazas únicas con las muestras dentro de la envolvente rectangular de coordenadas M2 históricas. Es un cribado descriptivo y no representa el dominio geológico, elegibilidad ni independencia. No se cambia el registro de cierre ni se escribe un nuevo dataset. Los valores negativos permanecen visibles como señales que requieren interpretar convenciones de censura.

| Indicador | Valor |
| --- | --- |
| Filas sample | 1022092 |
| Filas trace | 771361 |
| trace_id nulos en trace | 0 |
| Filas con trace_id repetido en trace | 0 |
| Li global numérico finito | 142448 |
| Latitud mín./máx. | -26.596, -13.408 |
| Longitud mín./máx. | -74.516, -67.639 |
| Filas sample en envolvente | 6851 |
| Enlace con trace_id único | 6851 |
| Li finito en cruce | 1599 |

## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | li_ppm |
| Filas | 6851 |
| Numéricos finitos | 1599 |
| Positivos | 1597 |
| Cero | 2 |
| Negativos | 0 |
| Media | 26.9425 |
| SD muestral | 122.272 |
| Mínimo | 0 |
| Q25 | 12.3 |
| Mediana | 17.2364 |
| Q75 | 26 |
| Q95 | 46 |
| Máximo | 3400 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 2 |
| (0.0, 5.0] | 19 |
| (5.0, 10.0] | 225 |
| (10.0, 20.0] | 712 |
| (20.0, 40.0] | 510 |
| (40.0, 60.0] | 85 |
| (60.0, 80.0] | 13 |
| (80.0, 100.0] | 11 |
| (100.0, 696.0] | 20 |
| (696.0, inf] | 2 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Material informado en el cruce

| Material | Filas | Li num. | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- |
| vein | 2 | 0 | — | — | — |
| — | 6849 | 1599 | 0 | 17.2364 | 3400 |

## Diccionario de campos: sample.csv

| Campo | Papel |
| --- | --- |
| sample_id | Identidad / procedencia / partición |
| sample_name | Campo original; semántica según fuente |
| latitude | Coordenada/intervalo (grados nominales) |
| longitude | Coordenada/intervalo (grados nominales) |
| loc_prec | Campo original; semántica según fuente |
| qgis_geom | Campo original; semántica según fuente |
| datum | Campo original; semántica según fuente |
| depth | Campo original; semántica según fuente |
| material | Campo original; semántica según fuente |
| rock_name | Campo original; semántica según fuente |
| protolith | Campo original; semántica según fuente |
| sample_description | Campo original; semántica según fuente |
| density | Campo original; semántica según fuente |
| comments | Campo original; semántica según fuente |
| qap_name | Campo original; semántica según fuente |
| sia_scheme | Campo original; semántica según fuente |
| frost_class1 | Campo original; semántica según fuente |
| frost_class2 | Campo original; semántica según fuente |
| frost_class3 | Campo original; semántica según fuente |
| quartz | Campo original; semántica según fuente |
| feldspar | Campo original; semántica según fuente |
| lithics | Campo original; semántica según fuente |
| facies | Campo original; semántica según fuente |
| texture | Campo original; semántica según fuente |
| p_velocity | Campo original; semántica según fuente |
| density_model | Campo original; semántica según fuente |
| heat_production | Campo original; semántica según fuente |
| heat_production_mass | Campo original; semántica según fuente |
| ref_id | Campo original; semántica según fuente |
| iso_id | Campo original; semántica según fuente |
| comp_id | Campo original; semántica según fuente |
| major_id | Campo original; semántica según fuente |
| trace_id | Campo original; semántica según fuente |
| rgroup_id | Campo original; semántica según fuente |
| age_id | Edad/contexto; unidad según encabezado |
| method_id | Campo original; semántica según fuente |
| country_id | Campo original; semántica según fuente |

## Diccionario de campos: trace.csv

| Campo | Papel |
| --- | --- |
| trace_id | Campo original; semántica según fuente |
| f_ppm | Concentración elemental nominal (ppm) |
| cl_ppm | Concentración elemental nominal (ppm) |
| br_ppm | Concentración elemental nominal (ppm) |
| i_ppm | Concentración elemental nominal (ppm) |
| h_ppm | Concentración elemental nominal (ppm) |
| c_ppm | Concentración elemental nominal (ppm) |
| n_ppm | Concentración elemental nominal (ppm) |
| p_ppm | Concentración elemental nominal (ppm) |
| s_ppm | Concentración elemental nominal (ppm) |
| al_ppm | Concentración elemental nominal (ppm) |
| as_ppm | Concentración elemental nominal (ppm) |
| ag_ppm | Concentración elemental nominal (ppm) |
| au_ppm | Concentración elemental nominal (ppm) |
| b_ppm | Concentración elemental nominal (ppm) |
| ba_ppm | Concentración elemental nominal (ppm) |
| be_ppm | Concentración elemental nominal (ppm) |
| bi_ppm | Concentración elemental nominal (ppm) |
| ca_ppm | Concentración elemental nominal (ppm) |
| cd_ppm | Concentración elemental nominal (ppm) |
| ce_ppm | Concentración elemental nominal (ppm) |
| co_ppm | Concentración elemental nominal (ppm) |
| cr_ppm | Concentración elemental nominal (ppm) |
| cs_ppm | Concentración elemental nominal (ppm) |
| cu_ppm | Concentración elemental nominal (ppm) |
| dy_ppm | Concentración elemental nominal (ppm) |
| er_ppm | Concentración elemental nominal (ppm) |
| eu_ppm | Concentración elemental nominal (ppm) |
| fe_ppm | Concentración elemental nominal (ppm) |
| ga_ppm | Concentración elemental nominal (ppm) |
| gd_ppm | Concentración elemental nominal (ppm) |
| ge_ppm | Concentración elemental nominal (ppm) |
| hf_ppm | Concentración elemental nominal (ppm) |
| hg_ppm | Concentración elemental nominal (ppm) |
| ho_ppm | Concentración elemental nominal (ppm) |
| in_ppm | Concentración elemental nominal (ppm) |
| ir_ppm | Concentración elemental nominal (ppm) |
| k_ppm | Concentración elemental nominal (ppm) |
| la_ppm | Concentración elemental nominal (ppm) |
| li_ppm | Concentración elemental nominal (ppm) |
| lu_ppm | Concentración elemental nominal (ppm) |
| mg_ppm | Concentración elemental nominal (ppm) |
| mn_ppm | Concentración elemental nominal (ppm) |
| mo_ppm | Concentración elemental nominal (ppm) |
| na_ppm | Concentración elemental nominal (ppm) |
| nd_ppm | Concentración elemental nominal (ppm) |
| ni_ppm | Concentración elemental nominal (ppm) |
| nb_ppm | Concentración elemental nominal (ppm) |
| os_ppm | Concentración elemental nominal (ppm) |
| pa_ppm | Concentración elemental nominal (ppm) |
| pb_ppm | Concentración elemental nominal (ppm) |
| pd_ppm | Concentración elemental nominal (ppm) |
| pm_ppm | Concentración elemental nominal (ppm) |
| pr_ppm | Concentración elemental nominal (ppm) |
| pt_ppm | Concentración elemental nominal (ppm) |
| rb_ppm | Concentración elemental nominal (ppm) |
| re_ppm | Concentración elemental nominal (ppm) |
| rh_ppm | Concentración elemental nominal (ppm) |
| ru_ppm | Concentración elemental nominal (ppm) |
| sb_ppm | Concentración elemental nominal (ppm) |
| sc_ppm | Concentración elemental nominal (ppm) |
| se_ppm | Concentración elemental nominal (ppm) |
| si_ppm | Concentración elemental nominal (ppm) |
| sm_ppm | Concentración elemental nominal (ppm) |
| sn_ppm | Concentración elemental nominal (ppm) |
| sr_ppm | Concentración elemental nominal (ppm) |
| ta_ppm | Concentración elemental nominal (ppm) |
| tb_ppm | Concentración elemental nominal (ppm) |
| te_ppm | Concentración elemental nominal (ppm) |
| th_ppm | Concentración elemental nominal (ppm) |
| ti_ppm | Concentración elemental nominal (ppm) |
| tl_ppm | Concentración elemental nominal (ppm) |
| tm_ppm | Concentración elemental nominal (ppm) |
| w_ppm | Concentración elemental nominal (ppm) |
| v_ppm | Concentración elemental nominal (ppm) |
| u_ppm | Concentración elemental nominal (ppm) |
| y_ppm | Concentración elemental nominal (ppm) |
| yb_ppm | Concentración elemental nominal (ppm) |
| zn_ppm | Concentración elemental nominal (ppm) |
| zr_ppm | Concentración elemental nominal (ppm) |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_2/research/gard_whole_rock_2019/sample.csv | 290283090 | 6d6a94f773e02bd231fe68bfe2fc1c2e6ab9372f64b558bd4b9e0199ab18134a |
| data/raw/model_2/research/gard_whole_rock_2019/schema_inventory.json | 1910 | ca55bd1ef26ec3aaf28e1531c84d259dfe8aa89181573411764fe97e31a7bcf9 |
| data/raw/model_2/research/gard_whole_rock_2019/trace.csv | 118513356 | b7d3ce8c64bf9e14037a2313f600c41c300035af4bc0143ff5f96e449eeaca22 |

## Interpretación del cruce descriptivo

La envolvente histórica contiene 6.851 filas de sample; el cruce recupera 1.599 valores finitos de Li, 1.597 positivos y dos ceros. No son observaciones admitidas: material, método, exposición, coordenadas y referencias requieren evaluación. La compilación publicada se describe como de más de un millón de muestras; ese tamaño editorial no equivale a la población local del cruce. No se reabre la adquisición.

## Registros históricos recuperados

- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
