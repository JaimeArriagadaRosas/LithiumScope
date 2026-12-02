# Auditoría de portabilidad de rutas

El control estático se ejecuta en el CI existente, solo en push a main, y en la validación local 5 → 3 → 1. No requiere entrenamiento ni depende de la ubicación del clon. Invocación desde un entorno con LithiumScope instalado (editable o PYTHONPATH apuntando a src):

    python scripts/validation/check_portability.py --report .cache/portability/report.json

Se enumeran los archivos registrados en el índice Git y se lee su contenido de trabajo actual. Se detectan rutas absolutas Windows, UNC, file URI, raíces POSIX locales y candidatos POSIX ambiguos. Los literales Python se decodifican mediante AST y los comentarios se inspeccionan por separado. Las cadenas interpoladas se analizan como una unidad; los componentes relativos, etiquetas de marcado y comodines relativos no se confunden con rutas absolutas. Los archivos de texto se inspeccionan también por patrones; URLs remotas reconocidas se excluyen.

- ERROR: rutas de máquina local de alta confianza en entradas operativas; texto operativo esperado no inspeccionable. Bloquea CI y preflight.
- REVIEW: rutas ambiguas de código operativo, rutas fijas en documentación y accesos directos a rutas fijas desde tests. Requiere revisión humana.
- INFO: procedencia en registros históricos, valores de pruebas, patrones de exclusión y patrones de cadenas reconocidos. Se conservan individualmente en el JSON, sin contarlos como advertencias operativas.
- OK: no hay errores ni advertencias pendientes dentro del alcance inspeccionado; pueden existir hallazgos informativos.

Se reporta archivo relativo, línea, categoría, contexto y gravedad, sin imprimir el valor de la ruta detectada. Las líneas de literales multilínea Python apuntan al inicio del literal. El JSON conserva la cobertura y omisiones; el informe de CI se adjunta como portability-audit, y el local se conserva junto a los logs de la operación. La consola limita el detalle, sin truncar el JSON.

No es una prueba exhaustiva de portabilidad: rutas construidas dinámicamente, rutas codificadas u ofuscadas, URLs de esquemas no reconocidos, binarios/archivos comprimidos, archivos sin seguimiento Git y archivos demasiado grandes u opacos no quedan certificados. Límite 16 MiB por archivo. Las raíces POSIX desconocidas o dependencias ambiguas requieren revisión, incluso en código operativo. Las pruebas con rutas fijas reales no deben confundirse con fixtures deliberados. No existe un catálogo de excepciones legacy.

No se corrigen rutas automáticamente: revisar y sustituir dependencias reales por PROJECT_ROOT, rutas relativas o entradas explícitas, y conservar evidencia original sellada. El informe distingue los hallazgos informativos de las advertencias y errores. Una ruta fija conservada como procedencia no acredita que el archivo original exista ni que el artefacto sea ejecutable en otro entorno. El análisis conserva sin cambios los registros originales.
