# Fregeneda-Almendra - biblioteca espectral

**Estado:** biblioteca espectral auxiliar registrada, sin incorporación automática a M2.

## Identidad y componentes

Lithium-dedicated spectral library for the Fregeneda-Almendra field, Zenodo 4575375, https://doi.org/10.5281/zenodo.4575375. El registro de software selecciona Guide for the spectral library.pdf y Spectral_library.zip. La biblioteca se investiga como referencia de firmas espectrales de materiales asociados a litio. No se localizaron los originales en data/raw del clon revisado.

## Compatibilidad y aporte

Un espectro de laboratorio no equivale a un píxel Sentinel-2: se requieren longitud de onda, unidad de reflectancia, función de respuesta espectral por banda, soporte y control de escala; la convolución de banda no genera una observación Li independiente. El origen geológico europeo tampoco certifica transferencia andina. Se conservan adaptadores y DOI en el registro del proyecto, pero no se acredita uso en los fits finales. No hay perfil de espectros verificable aquí, ni se inventa cantidad de muestras, cobertura o licencia.
## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| data/raw/model_2/fregeneda_almendra | No localizada en esta ruta |
| src/lithiumscope/datasets/management/registry.py | Presente |

## Registros históricos recuperados

- [DATASETS_AND_FEATURES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATASETS_AND_FEATURES.md)
- [datasets-quality-and-versioning.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/datasets-quality-and-versioning.md)
