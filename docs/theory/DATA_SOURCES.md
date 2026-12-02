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

## 2. Fuente histórica M1

Mamani, Wörner y Sempere (2010) estudiaron variaciones geoquímicas de rocas ígneas de los Andes centrales. La compilación registrada por Wörner y Mamani en GFZ/DIGIS reúne datos mayores, traza e isotópicos de rocas magmáticas de Perú, Chile y Bolivia. La publicación y la distribución de datos son objetos diferentes.

La fuente base del software, identificada como mamani09_public_mirror, procede de un mirror público del repositorio inshatazeen/Machine-learning-Rocks-Categorisation. No se certificó equivalencia byte a byte del mirror con una tabla oficial original. Debe conservarse esa limitación. El mirror aporta datos tabulares con nomenclatura histórica, no la garantía de que cada campo tenga método o ubicación verificados.

| Referencia | Identidad |
|---|---|
| Artículo de origen | DOI 10.1130/B26538.1 |
| Compilación institucional | DOI 10.5880/digis.e.2024.005 |
| Mirror usado | https://github.com/inshatazeen/Machine-learning-Rocks-Categorisation |

Las poblaciones de 1.120, 3.420, 3.263 y 3.028 corresponden a campañas y políticas distintas; no son cuatro estimaciones de un único tamaño fijo.

## 3. GEOROC y DIGIS

GEOROC compila observaciones geoquímicas de publicaciones. Las compilaciones por margen tectónico y tipo de roca se solapan: una misma medición puede aparecer en distintas distribuciones. La extracción histórica seleccionó roca total, Li medido, química compatible y coordenadas. Los metadatos bibliográficos se conservaron para investigar exposición y duplicación.

| Objeto registrado | Identidad |
|---|---|
| Convergent Margins | DOI 10.25625/PVFZCE |
| Rock Types | DOI 10.25625/2JETOA |
| Metadatos bibliográficos | DOI 10.25625/4EZ7ID |
| Portal y reglas | https://georoc.eu/ |

La armonización de hierro total, nombres y censura requiere una política explícita. No se debe confundir la concentración de una fase separada con roca total. El filtro del proveedor y el filtro local no necesariamente significan lo mismo.

### 3.1. Solapamiento examinado

En la revisión histórica de EDA, Andean Arc aportó 2.998 candidatas, 2.990 claves coincidentes con el histórico y 2.750 coincidentes con preparadas. La revisión de Granite/Rhyolite identificó 8.234 candidatas, 221 claves históricas exactas y 205 preparadas. Estos conteos son de auditorías de fuente, no número de nuevas muestras admitidas.

La elevada coincidencia de Andean Arc indica escaso valor de concatenación indiscriminada. Las compilaciones de granito/riolita pueden contener ambientes intraplaca ajenos al soporte objetivo. Se investigaron como transferencia, sin convertirlas automáticamente en población operativa.

## 4. Fuentes dirigidas M1

Los datos de las siguientes fuentes fueron examinados durante el cierre de adquisición. Las cifras corresponden al registro histórico del proyecto, no al tamaño universal de cada publicación.

| Fuente | Material / interés | Resultado del cribado |
|---|---|---|
| Chen et al. (2020), DOI 10.1038/s41467-020-19106-z | Geoquímica de arcos volcánicos globales. | 3.680 Li positivos; 1.588 compatibles con al menos un fold, 1.482 ≤20 ppm, cuatro >40 y ninguno >60. |
| Meixner et al. (2020), DOI 10.1007/s00126-019-00915-2 | Concentraciones e isótopos de litio. | 80 registros principales con Li positivo; solo SiO2 entre 22 químicos canónicos; identidad no resuelta. |
| Fernández-Turiel et al. (2020), DOI 10.20350/DIGITALCSIC/10527 | Shoshonitas de la Puna. | Seis filas de roca total con química canónica y Li 19,96–29,64; ninguna compatible en cinco folds. |
| Abat et al. (2025), DOI 10.60520/IEDA/113778 | Macusani, SE Perú. | 29 registros; 22 positivos (310–4160 ppm), ocho QC, 20 posibles duplicados; cuarentena y exposición compartida. |
| Ramírez-Briones et al., DOI 10.1093/petrology/egaf041 | Literatura de origen investigada. | No se atribuye incorporación productiva sin registro de admisión. |

Chen ofrece soporte principalmente en concentraciones bajas, por lo que su gran número de observaciones no resuelve la escasez de la cola. Meixner puede ser pertinente científicamente aun cuando no proporcione el esquema necesario. Una publicación excluida del entrenamiento conserva valor como contexto.

### 4.1. Cierre experimental

Se compararon control histórico enriquecido, aumento sintético archivado y tres hipótesis de incorporación/ponderación. C2 limitó la contribución de candidatos compatibles por fold y banda. Se registró peso máximo individual 0,10 hasta 40 ppm y 0,25 por encima, y masa efectiva nueva ≤10% de la histórica TRAIN por banda. No son estimaciones calibradas de incertidumbre.

C2 obtuvo RMSE medio 7,053262 ppm frente a 7,074911 del control; la cola empeoró de 24,888575 a 25,093647 ppm. No superó las guardas y no se aprobaron nuevas filas para ese cierre. Se cerró la línea de búsqueda útil del proyecto; no implica inexistencia universal de otras fuentes.

McDermitt, Dutt y Leinster no se convirtieron en una nueva línea operativa aprobada. Su existencia en registros de investigación no implica uso efectivo.

## 5. Fuentes M2

### 5.1. Etiquetas geoquímicas y observaciones de superficie

M2 necesita simultáneamente una observación de Li con localización admisible y una escena/parche compatible. La etiqueta conserva incertidumbre de método y asociación espacial. Sentinel-2 no aporta Li medido.

La cohorte histórica de 706 observaciones y 66 grupos se conserva como referencia retrospectiva. La expansión histórica de 783 y la preparación dirigida de 759 filas son conjuntos distintos; no asumir equivalencia entre sus registros.

### 5.2. Fuentes investigadas

| Fuente | Objeto y decisión registrada |
|---|---|
| Sarchi et al., Puna (2023), DOI 10.1594/PANGAEA.954626 | Incluye aguas, sales, salmueras, sedimentos y roca; filtrar material y revisar transferencia. Diferida en cierre M2. |
| Gard, Hasterok y Halpin (2019), DOI 10.5194/essd-11-1553-2019 | Compilación global de más de un millón de muestras en el artículo; contiene datos de otras compilaciones, incluido GEOROC. Unión de tablas por clave, subset regional y control de exposición. |
| Gard, dataset DOI 10.5281/zenodo.2592822 | Distribución original registrada; versión 1.1.0 Zenodo 3359791 examinada para revisión local. |
| McGee et al. (2025), DOI 10.60520/IEDA/113990; artículo 10.30909/vol/kotd5867 | Geoquímica volcánica Carrán–Los Venados; revisión de enlace Li-coordenadas, unidades y transferencia climática. Diferida. |
| La Negra, DOI 10.6084/m9.figshare.32181333 | Cinco sitios de roca reportados, digestión parcial; no equiparar suelo/roca. Diferida. |
| GEOROC 77 provisional y combinado M1 | Exposición conocida; no independientes. Se examinan identidad, publicación, litología y método. |
| Macusani | Concentraciones altas y procedencia compleja; no admisión automática M2. |

La revisión local de Gard no se debe confundir con una incorporación masiva. Los originales y join sample.trace_id → trace.trace_id deben corresponder a la versión identificada. El artículo de Gard et al. describe una compilación heterogénea y reconoce GEOROC como una de sus fuentes, justificando revisar solapamientos.

### 5.3. Cribado y cierre

El inventario dirigido histórico contabilizó 19.385 registros, 1.649 candidatos iniciales, 939 ordinarios, 639 sin conflicto exacto, 265 coordenadas, 253 grupos a 100 m y 250 sin conflicto de clase. Se registraron 16/16 consultas de escenas y 7/8 pilotos con QA. Un piloto no es una muestra de entrenamiento.

Se priorizó cubrir grupos y clases con menor soporte, con límites de ocho nuevos por grupo y diez por publicación. Se exigió separación de 1 km entre nuevas localizaciones, una representación por cluster y revisión de calidad diez bandas/SCL. Son decisiones preventivas de desarrollo, no demostración de independencia. El cierre conservó TEST histórico y recuperó parches problemáticos en copia separada.

La población preparada final de 759 filas y 755 elegibles TRAIN no se deriva simplemente de sumar los candidatos iniciales. El manifest y sus disposiciones son la fuente de identidad.

## 6. Sentinel-2

Las escenas se consultan mediante STAC Earth Search, colección sentinel-2-l2a. El catálogo describe assets, tiempos y atributos; una consulta con resultados no garantiza que los píxeles del sitio tengan calidad suficiente.

| Elemento | Evidencia |
|---|---|
| Escena | ID, fecha y colección. |
| Geometría | Coordenadas, CRS, resolución y ventana. |
| Bandas | Orden, escala/offset y representación. |
| Calidad | Nodata, SCL, cobertura y criterios de admisión. |
| Identidad | Hashes de archivos y sidecars. |

La ventana canónica es 640 m, 32×32 a 20 m. El bloque red-edge requiere assets de la escena asociada. No sustituir un parche por otro sin registrar cambio de observación. Dos escenas de la misma localización pueden diferir por estación, humedad, vegetación o condiciones atmosféricas.

## 7. Bibliotecas espectrales auxiliares

Fregeneda–Almendra y GREENPEG se registraron como fuentes auxiliares de investigación (DOI 10.5281/zenodo.4575375 y 10.5281/zenodo.6518319, respectivamente según inventario histórico; comprobar ficha de cada objeto antes de reutilizar). El código dispone de adaptadores y respuestas de banda, lo que no prueba incorporación al entrenamiento.

Un espectro de laboratorio no reproduce automáticamente un píxel satelital. Para simular respuesta de banda se requiere longitud de onda, unidad, función de respuesta y soporte; no extrapolar fuera del rango medido. Los objetos pueden describir materiales particulares sin representar una población espacial independiente.

## 8. Demostración integrada

El conjunto versionado de diez casos se vincula a Castro et al. (2021) mediante el repositorio siwill22/andes_paleoelevation, commit cc00b161ace1be8bd9ed46d306a8ac3b2dc39ecc y archivo datafiles/geoch_Castro++2021.csv. La licencia del repositorio se registra como MIT; comprobar por separado la procedencia y condiciones de datos subyacentes antes de redistribuir.

Es una referencia conocida para comprobación de inferencia y comportamiento integrado. No es una cohorte ciega. Los valores de Li se utilizan retrospectivamente y no en las entradas de estimadores.

## 9. Independencia y representatividad

El inventario de exposiciones debe incluir fuentes consultadas en EDA, búsquedas, comparaciones y demostración, aunque no hayan contribuido filas a un fit. Los DOI 10.5281/zenodo.4575375 y 10.5281/zenodo.6518319 están registrados en la revisión de procedencia; su coincidencia no prueba identidad de muestra.

Las revisiones de GEOROC, SERNAGEOMIN y otras fuentes externas no certificaron una cohorte genuinamente independiente. Una etiqueta nueva o una separación nominal no garantiza ausencia de exposición. La custodia prospectiva requiere revisión documental y compromiso de etiquetas antes de inferencia.

## 10. Evidencia y referencias

Los conteos y decisiones de este capítulo proceden de los registros históricos M1_FUENTES_Y_CIERRE, M1_REFINAMIENTO_FINAL_EDA_DATOS_20261128 y M2_EDA_INTEGRAL_20261201 (revisión 706f7a3f), contrastados con los contratos actuales. No constituyen una descarga o readmisión de fuentes en esta revisión.

La bibliografía científica se apoya en Mamani et al. (2010), Wörner y Mamani (compilación GFZ), GEOROC/DIGIS, Meixner et al. (2020), Chen et al. (2020), Gard et al. (2019) y los registros originales por DOI indicados. Se distingue identificación histórica de verificación bibliográfica editorial: no se certifica la totalidad de los suplementos ni sus licencias mediante esta exposición.
