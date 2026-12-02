# Geología, geoquímica y teledetección

## 1. Alcance geológico

Los datos de roca total y de superficie satelital describen escalas y mecanismos diferentes. El primero conserva información química de una muestra; el segundo integra señales radiométricas de una superficie que puede contener suelo, vegetación, roca, sombra o humedad. La relación entre ambos es una hipótesis estadística condicionada por el lugar y la procedencia.

La compilación de Mamani, Wörner y Sempere (2010) estudia variaciones de rocas ígneas del oroclino andino central y su relación con generación de magma y evolución cortical. Su ámbito aproximado de 13–18° S corresponde al estudio original, no al dominio universal de las muestras del repositorio.

## 2. Contexto tectónico andino

La subducción de la placa oceánica bajo el margen continental sudamericano permite transferencia de fluidos, fusión parcial del manto y evolución de magmas durante ascenso y almacenamiento. La geometría de subducción, espesor y composición cortical, cristalización y asimilación pueden variar regionalmente y a través del tiempo.

```mermaid
flowchart LR
    A[Subducción y fluidos] --> B[Fusión parcial]
    B --> C[Generación de magma]
    C --> D[Ascenso y almacenamiento]
    D --> E[Cristalización y asimilación]
    E --> F[Rocas de composición diversa]
    F --> G[Muestreo geoquímico]
```

Este esquema conceptual no representa una sección geológica medida. No todos los magmas siguen la misma trayectoria. Una ubicación por sí sola no determina mineralogía ni concentración; puede funcionar como indicador de contextos geológicos correlacionados.

### 2.1. Procesos de diferenciación

La cristalización fraccionada retira fases minerales del líquido. Los elementos que se incorporan preferentemente a los cristales disminuyen en el líquido residual; los incompatibles pueden concentrarse. Para un modelo ideal de Rayleigh:

$$
C_l=C_0 F^{D-1}
$$

$C_l$ es la concentración residual, $C_0$ la inicial, $F$ la fracción de líquido remanente y $D$ el coeficiente de distribución global sólido/líquido. Si $D<1$, la concentración residual aumenta al disminuir $F$. Esta relación presupone un modelo ideal y $D$ constante; no es una fórmula aplicada por el predictor M1 para calcular litio.

Mezcla de magmas, fluidos, alteración hidrotermal y meteorización complican la interpretación. Dos rocas con SiO2 semejante pueden diferir en Li por historia de origen, minerales y movilidad posterior.

### 2.2. Materiales y unidad de observación

| Material | Qué representa | Implicación para los modelos |
|---|---|---|
| Roca total | Composición promedio de la muestra analizada. | Compatible con la pregunta de M1 bajo control de método y unidad. |
| Mineral individual | Composición de una fase específica. | No intercambiable con roca total. |
| Vidrio volcánico | Fracción amorfa o componente separado. | Requiere política de material propia. |
| Salmuera o agua | Medio acuoso y solutos. | No se mezcla directamente con concentración de roca. |
| Suelo/sedimento | Material superficial mezclado y alterado. | Puede no corresponder a la unidad geológica de entrenamiento. |
| Muestra de subsuelo | Material a cierta profundidad. | No garantiza que Sentinel-2 observe ese material. |

La comparación de fuentes debe conservar material, preparación, digestión, analito y unidad. No se justifica transferir una etiqueta de salmuera a un parche de roca únicamente por proximidad.

## 3. Geoquímica del litio

El litio es un elemento alcalino ligero. Su comportamiento depende de la mineralogía, el estado evolutivo del magma, fluidos y procesos superficiales. Puede enriquecerse en sistemas graníticos y pegmatíticos evolucionados y también concentrarse por procesos hidrogeológicos en cuencas cerradas. Son mecanismos distintos.

| Contexto | Ejemplos | Alcance |
|---|---|---|
| Roca dura | Pegmatitas con espodumena, petalita o micas litiníferas. | Una muestra de roca total no permite inferir distribución mineral o ley explotable sin evidencia adicional. |
| Sistemas volcánicos | Rocas y productos de diferenciación, alteración o fluidos. | Contexto de numerosos registros andinos; Li puede variar ampliamente. |
| Salares | Salmueras y depósitos evaporíticos. | Requieren datos hidroquímicos e hidrogeológicos propios. |
| Arcillas y sedimentos | Retención e incorporación en fases finas. | Unidades y mecanismos pueden diferir de roca ígnea. |

Meixner et al. (2020) y Chen et al. (2020) fueron examinados durante la revisión de fuentes. Su utilidad no es sustituir una medición de la muestra sino contextualizar heterogeneidad y procedencia.

### 3.1. Concentración y contenido

Para fracción másica $c=m_{Li}/m_{muestra}$:

$$
Li_{\rm ppm}=10^6c,\qquad Li_{\%}=100c
$$

En una muestra sólida, 1 ppm en masa equivale a 1 mg/kg o 1 µg/g. Por ejemplo, 25 ppm corresponden a 25 mg/kg, es decir 0,0025 % en masa. La equivalencia entre mg/L y ppm requiere densidad y medio; no se presume en salmueras.

La concentración de Li elemental no equivale a concentración de Li2O. Una conversión estequiométrica hipotética para masas equivalentes usa las masas molares:

$$
w_{Li}=w_{Li_2O}\frac{2M_{Li}}{2M_{Li}+M_O}
$$

Esta conversión no autoriza equiparar materiales, métodos ni valores faltantes. No es una transformación general aplicada a los datos M1.

### 3.2. Medición analítica

ICP-MS mide iones por relación masa/carga después de introducir y ionizar la muestra preparada. El resultado depende de digestión, calibración, interferencias, blancos, límites y matriz. Los sufijos de columnas no certifican por sí mismos que todos los registros emplearon exactamente el mismo método.

Un valor reportado como menor que LOD no es una medición exacta de cero. Las reglas de sustitución del pipeline son aproximaciones de tratamiento. Los metadatos de método, límite, incertidumbre y publicación deben permanecer distinguibles de la concentración final.

## 4. Óxidos y elementos traza

Los óxidos mayores caracterizan composición global de roca. Los elementos traza aportan información sobre diferenciación, mineralogía, fuente, fluidos y procesos de cristalización, dependiendo del ambiente.

| Variable | Interpretación geológica general, no causalidad individual |
|---|---|
| SiO2 | Componente principal y descriptor de evolución/composición silícica. |
| Al2O3 | Aluminio en feldespatos y otras fases; relacionado con saturación de alúmina. |
| MgO | Asociado a fases magnésicas y composición máfica. |
| Fe2O3 | Hierro expresado según convención analítica; distinguir hierro total. |
| CaO | Plagioclasas, piroxenos, carbonatos y otros componentes. |
| Na2O y K2O | Álcalis; contexto de clasificación y diferenciación. |
| TiO2 | Fases con titanio y evolución magmática. |
| MnO y P2O5 | Componentes minoritarios en óxidos y fases como apatito. |

| Traza | Contexto general |
|---|---|
| Rb, Cs | Alcalinos que pueden acompañar diferenciación y enriquecimiento residual. |
| Ba, Sr | Partición en feldespatos y otras fases; útiles para procesos de cristalización. |
| Nb, Ta, Zr, Hf | Elementos de alto potencial iónico; evolución, fuente y accesorios. |
| Th, U | Incompatibilidad relativa y procesos magmáticos/fluidos. |
| Pb | Fuente, contaminación cortical y movilidad. |
| V | Fases máficas y óxidos; sensibilidad al estado redox. |

Estas asociaciones no convierten un valor aislado en diagnóstico inequívoco de litio. La composición total, mineralogía y contexto condicionan el significado.

### 4.1. Hierro y suma analítica

FeO y Fe2O3 representan convenciones distintas de oxidación y masa. La expresión de hierro total como equivalente puede requerir la razón de masas molares, por ejemplo convertir FeO equivalente a Fe2O3 equivalente mediante $M_{Fe_2O_3}/(2M_{FeO})$. El procedimiento requiere conocer la convención original; no debe confundirse con medición del estado de oxidación.

La suma de óxidos sin agua se empleó como control de calidad (94–102 según política histórica). Un total cercano a 100 no demuestra que cada analito sea correcto. Agua, pérdida por ignición, métodos y normalización cambian la interpretación. Las muestras excluidas deben tener causa explícita.

### 4.2. Razones petrológicas

La suma de álcalis y las relaciones Mg/Fe, Al/álcalis y K/Mg ayudan a representar composición. El índice A/CNK petrológico convencional utiliza cantidades molares de óxidos; el descriptor A_CNK_proxy del proyecto utiliza proporciones de masa tal como están en la tabla. El Mg_Number implementado tampoco es un Mg# molar de Mg y Fe²⁺. Los nombres se preservan por compatibilidad, no para atribuirles una equivalencia mineralógica.

## 5. Geografía y escala

El sistema de coordenadas y datum determinan cómo interpretar latitud y longitud. Una precisión numérica de muchos decimales no prueba exactitud de campo. El código comprueba rangos y consistencia de aliases, pero el origen de coordenadas exige evidencia documental.

La distancia de dos posiciones puede estimarse sobre una esfera:

$$
a=\sin^2\frac{\Delta\varphi}{2}+\cos\varphi_1\cos\varphi_2\sin^2\frac{\Delta\lambda}{2},
\quad d=2R\arcsin\sqrt a
$$

$\varphi$ y $\lambda$ se expresan en radianes; $R$ es el radio adoptado. Esta distancia de gran círculo aproxima geodesia, no mide distancia real por terreno. Los grupos por celdas angulares representan una unidad de partición; una celda de 0,5° no tiene el mismo ancho métrico en todas las latitudes.

La identidad física de un sitio requiere más que proximidad. Las observaciones repetidas pueden corresponder a réplicas, litologías diferentes o campañas distintas.

## 6. Fundamentos de teledetección óptica

La radiación incidente interactúa con la superficie mediante reflexión, transmisión y absorción. La reflectancia es una relación adimensional de radiación reflejada respecto a incidente bajo condiciones especificadas. El sensor mide radiancia, que se procesa para obtener productos de reflectancia.

Una banda espectral integra respuesta sobre un intervalo de longitudes de onda:

$$
\rho_b\approx\frac{\int \rho(\lambda)S_b(\lambda)\,d\lambda}
{\int S_b(\lambda)\,d\lambda}
$$

$S_b$ representa la respuesta espectral de la banda. Esta expresión conceptual muestra por qué dos instrumentos con centros similares pueden medir valores diferentes. Un índice de bandas no reproduce un espectro de laboratorio de alta resolución.

### 6.1. Sentinel-2 MSI

Sentinel-2 observa superficie terrestre mediante bandas visibles, NIR, red-edge y SWIR (Drusch et al., 2012; documentación ESA). El producto L2A proporciona información de reflectancia de superficie y una capa de clasificación de escena. La resolución nativa depende de la banda.

| Banda | Región | Centro aproximado (nm) | Resolución nativa |
|---|---|---:|---:|
| B02 | Azul | 490 | 10 m |
| B03 | Verde | 560 | 10 m |
| B04 | Rojo | 665 | 10 m |
| B05 | Red-edge | 705 | 20 m |
| B06 | Red-edge | 740 | 20 m |
| B07 | Red-edge | 783 | 20 m |
| B08 | NIR ancho | 842 | 10 m |
| B8A | NIR estrecho | 865 | 20 m |
| B11 | SWIR | 1610 | 20 m |
| B12 | SWIR | 2190 | 20 m |

Los centros son nominales y varían ligeramente con plataforma/respuesta. El contrato nuevo de parche utiliza 32×32 píxeles a 20 m: una ventana de 640×640 m (0,4096 km²). Remuestrear una banda de 10 m a 20 m cambia la representación y no crea información nueva.

### 6.2. Significado físico de las regiones

- El visible responde a color, pigmentos, óxidos y condiciones de iluminación.
- El NIR es sensible a estructura de vegetación y contraste con rojo.
- Red-edge capta la transición espectral ligada a pigmentos y estructura de vegetación.
- SWIR responde, entre otros factores, a humedad, agua ligada y algunas absorciones minerales.

Estas señales no son exclusivas. La vegetación puede ocultar la roca; la topografía crea sombras; la humedad cambia reflectancia y los minerales pueden compartir respuestas amplias.

### 6.3. Números digitales y reflectancia

La conversión radiométrica por banda usa escala y offset cuando están definidos:

$$
\rho_b = DN_b\,a_b+b_b
$$

El bloque red-edge implementado utiliza valores STAC de escala y offset, conservando nodata. El bloque histórico de 126 descriptores preserva su representación base; no se afirma que todas sus estadísticas estén en reflectancia física homogénea. Un cambio de escala aditiva altera índices normalizados: $(a-b)/(a+b)$ es invariante a un factor común no nulo, no a offsets arbitrarios.

## 7. Calidad superficial y asociación de etiquetas

La Scene Classification Layer distingue categorías de superficie, sombra y nubes. Su empleo permite revisar calidad de observaciones; una escena con nubosidad global baja aún puede contener un parche inutilizable. El control debe examinar cobertura conjunta, nodata, calidad y escena específica.

La etiqueta M2 proviene de una observación de Li asociada a una localización. Si un parche contiene varios materiales o una muestra representa subsuelo, la etiqueta no describe necesariamente toda la ventana. Esto introduce incertidumbre de supervisión y dependencia entre observaciones.

```mermaid
flowchart TD
    A[Muestra de laboratorio] --> B[Li observado y procedencia]
    C[Escena satelital] --> D[Ventana multibanda]
    B --> E[Asociación por sitio]
    D --> E
    E --> F[Etiqueta y descriptores]
    F --> G[Clasificador de prioridad relativa]
```

## 8. Alcance de la inferencia geológica

M1 puede aprender relaciones empíricas de composición y concentración, no reconstruir necesariamente el proceso geológico causal. M2 puede identificar patrones superficiales asociados con etiquetas en su ámbito de entrenamiento; no mide directamente litio, masa, reservas o viabilidad de explotación.

La evaluación geológica real requiere cartografía, muestreo, mineralogía, métodos analíticos y, según pregunta, información de subsuelo e hidrogeología. Las predicciones orientan revisión de evidencia, no sustituyen esas actividades.

## 9. Fuentes

Mamani et al. (2010); Wörner y Mamani (2021, compilación registrada en GFZ/DIGIS); Meixner et al. (2020); Gard et al. (2019); Chen et al. (2020); Drusch et al. (2012); ESA/Copernicus, documentación MSI y procesamiento L2A. Las fórmulas de Rayleigh, estequiometría y geodesia son fundamentos explicativos; no representan por sí mismas procedimientos de ajuste del software.

## Contexto del enriquecimiento de litio en los Andes

Chen et al. (2020) estudiaron la composición de magmas de arco a escala global y relacionaron el enriquecimiento con grados menores de fusión del manto y mayor diferenciación intracortical, favorecida en arcos de corteza gruesa. Esto da fundamento a investigar indicadores geoquímicos y contexto tectónico conjuntamente. No demuestra que una variable particular del estimador sea causal.

En una idealización de cristalización en equilibrio, con concentración inicial C0, fracción de líquido F y coeficiente global de partición D, el balance de masa es C0 = F Cl + (1-F) Cs, donde Cs = D Cl. Despejando:

$$
C_l=\frac{C_0}{F+D(1-F)}
$$

Si D es menor que uno, la concentración del líquido residual aumenta al reducirse F. Esta ecuación es distinta de la ley de Rayleigh para cristalización fraccionada: ambas requieren supuestos diferentes. Se presenta para fundamentar la hipótesis de enriquecimiento; no forma parte de los cálculos de inferencia de M1 o M2.

Los sistemas de salares incorporan además movilización, transporte hidrológico y acumulación en cuencas. Sarchi et al. (2023) estudiaron contenidos e isótopos de Li, Sr y Nd en muestras de los salares Diablillos, Ratones y Centenario, distinguiendo materiales superficiales, agua y otros soportes. La procedencia de una concentración de Li debe interpretarse antes de utilizarla: una muestra de roca no equivale a una salmuera ni a la media de un parche multiespectral. Estas diferencias explican la necesidad de cribado de material en las fuentes candidatas.

Referencias originales: Chen et al. (2020), DOI 10.1038/s41467-020-19106-z; Sarchi et al. (2023), DOI 10.1007/s00126-023-01181-z y dataset 10.1594/PANGAEA.954626.
