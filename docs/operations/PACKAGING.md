# Distribución y empaquetado

Distinguir tres productos: código instalable (wheel/sdist), bundle de modelos y paquete de evidencia científica. Los pesos y datasets brutos no pertenecen al repositorio de código; no confundir un paquete de evidencia con el release de modelos.

## Evidencia

La opción 3 → 6 ejecuta selección e inventario, limpieza protegida, empaquetado y restauración verificada según contratos disponibles. No entrena, activa ni publica automáticamente. Puede bloquearse por dependencias o selecciones no verificables. El ZIP scientific-evidence.zip y el histórico privado son artefactos separados. Los manifiestos identifican las fuentes, hashes y cambios de representación; los pesos se verifican localmente, pero no se incluyen en el ZIP de evidencia.

Los resultados quedan en results/packaging/packages/ y el histórico local en results/packaging/historical/. Retener originales hasta verificar copia/restauración; no borrar entradas selladas, artefactos activos, evidencia única ni directorios desconocidos. La restauración de evidencia no equivale a reproducir todos los fits. La preparación y los refinamientos que requieren comprobación integral desde un clon limpio deben verificarse aparte.

## Instalación de modelos

La opción 4 localiza assets -artifacts.zip de releases, comprueba hashes, manifiestos, extracción segura y deserialización; solo entonces registra la instalación. Separar candidato, modelo instalado, modelo activo y publicación. El release de referencia documentado del 14/11/2026 es [lithiumscope-training_20261106_111653_m0300](https://github.com/JaimeArriagadaRosas/LithiumScope/releases/tag/lithiumscope-training_20261106_111653_m0300), M1 SVM y M2 CatBoost histórico. Consultar el registro local para saber qué está activo; no asumir que un cierre experimental es un release publicado.

## Software y publicación

Construir wheel/sdist en entorno aislado; verificar recursos de build, configuración efectiva y arranque fuera del checkout. Validar inferencia, instalación y suite. Registrar commits propios de cada entrenamiento y firma de artefactos. Revisar privacidad, permisos y hashes; publicar únicamente con autorización y criterios científicos satisfechos. El PDF de demostración puede distribuirse por separado.

[Arquitectura Distribution](../architecture/DISTRIBUTION.md) · [Results](../architecture/RESULTS.md) · [Instalación](INSTALLATION.md).
