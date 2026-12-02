# Operaciones

## 1. Alcance operativo

Esta sección documenta los procedimientos necesarios para instalar, configurar, ejecutar, verificar y mantener el software. Se refiere a las operaciones disponibles en el checkout y, cuando corresponde, a las instalaciones independientes del repositorio. No constituye una descripción de la arquitectura interna ni una exposición de los fundamentos científicos.

Las instrucciones distinguen operaciones de consulta, inferencia, preparación, ajuste y mantenimiento. Cada operación tiene requisitos propios; iniciar la aplicación no implica que todos estén disponibles.

## 2. Modalidades de utilización

| Modalidad | Requisitos previos | Resultado |
|---|---|---|
| Inferencia individual | Modelo activo compatible y entrada tabular o multibanda. | Predicción, diagnóstico y archivo de resultados. |
| Inferencia integrada | Ambos modelos activos, entradas asociables por caso. | Predicciones independientes, análisis conjunto, PDF y Excel. |
| Demostración | Casos versionados, modelos compatibles y parches disponibles o recuperables. | Entregable predictivo con comprobación retrospectiva. |
| Exploración de datos | Fuente local identificada. | EDA descriptivo y revisión de calidad/procedencia. |
| Preparación | Fuente y EDA compatibles con el protocolo. | Matriz, población, controles y evidencia de tratamientos. |
| Competencia | Dependencias científicas, fuente y preparación admitidas. | Evaluación de familias, ranking y candidato cuando procede. |
| Fine-tuning | Referencia de entrenamiento completa y contratos compatibles. | Ajuste dirigido, comparación y evidencia de candidato. |
| Validación del software | Checkout con suite y dependencias de desarrollo. | Resultado de pruebas, cobertura y comprobaciones técnicas. |
| Mantenimiento | Workspace inactivo y evidencias verificables. | Inventario, limpieza protegida, paquete y comprobantes. |

## 3. Recorridos operativos

```mermaid
flowchart TD
    A[Instalación] --> B[Configuración y preboot]
    B --> C{Objetivo}
    C -->|Inferencia| D[Instalar o verificar modelo activo]
    D --> E[Preparar entradas compatibles]
    E --> F[Predecir]
    C -->|Desarrollo científico| G[Verificar fuentes]
    G --> H[EDA y preparación]
    H --> I[Competencia]
    I --> J[Refinamiento dirigido]
    J --> K[Evaluación del candidato]
    C -->|Verificación técnica| L[Suite de software]
    F --> M[Consultar evidencias]
    K --> M
    L --> M
    M --> N[Empaquetado cuando corresponda]
```

El recorrido científico es una guía de dependencias, no una orden de volver a ejecutar todas las etapas. Una ejecución completa compatible puede reutilizarse. La inferencia no necesita entrenar nuevamente los modelos; necesita artefactos instalados y entradas válidas.

### 3.1. Primera utilización

1. Preparar el entorno y las dependencias de la modalidad elegida.
2. Iniciar la aplicación y comprobar el estado de preboot.
3. Consultar el registro activo si se pretende predecir.
4. Instalar un release compatible si no se dispone de modelos activos.
5. Seleccionar una operación y verificar las entradas solicitadas.
6. Conservar la ubicación de las salidas y los identificadores de operación.

### 3.2. Trabajo con resultados existentes

Consultar un PDF, una tabla EDA o las métricas de un entrenamiento no requiere volver a ejecutar la operación original. La consulta utiliza evidencias registradas. La reconstrucción de un PDF, la recuperación de evidencia y la reanudación de un entrenamiento son acciones diferentes.

### 3.3. Mantenimiento y distribución

Antes de realizar mantenimiento, finalizar operaciones que escriban en el workspace. El empaquetado científico utiliza inventario y dependencias verificadas; no crea automáticamente un release ni activa modelos. La publicación requiere una decisión separada.

## 4. Estados y advertencias

| Estado | Acción recomendada |
|---|---|
| Completado / OK | Revisar los resultados y conservar su identidad. |
| Parcial / incompleto | Identificar evidencia faltante y condiciones de recuperación. |
| Bloqueado | Resolver el requisito indicado sin deshabilitar las guardas. |
| Cancelado | Conservar avances verificables y comprobar compatibilidad antes de reanudar. |
| Error | Consultar la operación y traza correspondiente; no borrar históricos para ocultar el fallo. |
| Abstención predictiva | Revisar cobertura, contrato de entrada y aplicabilidad; no convertir en score cero. |

Una advertencia de aplicabilidad no equivale a un error del sistema. Una ejecución técnica exitosa tampoco garantiza validez científica ni autorización de promoción.

## 5. Documentación operativa

| Documento | Consultar para |
|---|---|
| [Instalación](INSTALLATION.md) | Preparar Python, dependencias, workspace y primera ejecución. |
| [Utilización](USAGE.md) | Ejecutar cada opción del menú y los comandos administrativos. |
| [Configuración](CONFIGURATION.md) | Interpretar parámetros, modificar políticas de forma controlada y conocer sus efectos. |
| [Variables de entrada y salida](INPUT_OUTPUT_VARIABLES.md) | Preparar tablas e imágenes, verificar esquemas y entender los campos producidos. |
| [Reproducibilidad](REPRODUCIBILITY.md) | Identificar, continuar, comprobar y reconstruir ejecuciones. |
| [Empaquetado](PACKAGING.md) | Mantener evidencia, construir distribuciones y verificar restauración. |
