# Fundamentos científicos

LithiumScope apoya la exploración de litio en el contexto geológico de los Andes. Estima concentración geoquímica de muestras y prioriza espacialmente casos con observaciones satelitales; no estima reservas, recuperabilidad metalúrgica, rentabilidad ni probabilidad certificada de yacimiento.

## Dos problemas complementarios

M1 es una regresión supervisada: aprende una función de características de la muestra hacia concentración de Li en ppm. La composición de roca, los elementos traza y el contexto geológico son señales indirectas; relaciones aprendidas no son pruebas causales ni sustituyen un análisis químico.

M2 es una clasificación/prospectividad relativa: un parche multibanda refleja propiedades de superficie, vegetación, humedad, mineralogía y condiciones de adquisición. El litio no se mide directamente por Sentinel-2. Las etiquetas derivan de información geoquímica y dependen de su representatividad espacial y de un umbral de concentración. La inferencia espectral se mantiene separada de M1.

## Diseño metodológico

La calidad y procedencia de muestras es tan importante como la elección de estimador. Se comparan familias bajo contratos de población, features y particiones explícitos; los tratamientos se estiman dentro de TRAIN. La evidencia de desarrollo distingue una comparación pareada de una comparación meramente descriptiva y de un holdout externo independiente.

El análisis exploratorio describe distribución, censura, datos faltantes, correlaciones, heterogeneidad, cobertura espacial y calidad de observación. No se utiliza TEST para ajustar una política de predicción. Las advertencias de dominio delimitan el uso de una inferencia. La integración ocurre después de predecir, por identificador, como apoyo a priorización.

[Datos](DATA_AND_FEATURES.md) · [M1](MODEL_1.md) · [M2](MODEL_2.md) · [Validación](VALIDATION.md) · [Decisión integrada](INTEGRATED_DECISION.md) · [Referencias](REFERENCES.md).
