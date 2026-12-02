# CLI

## 1. Responsabilidad y alcance

El paquete `src/lithiumscope/cli/` implementa la interacción por consola. Convierte decisiones del usuario en invocaciones explícitas de servicios, valida selecciones, presenta progreso y controla el retorno al menú.

La interfaz no define estimadores, métricas científicas ni reglas de promoción. Los comandos dependen de los servicios que poseen cada operación; los servicios no necesitan conocer el menú para funcionar. Esta separación permite probar navegación, cancelación y errores de entrada sin realizar descargas o entrenamientos.

## 2. Organización interna

```text
cli/
├── menu.py
├── diagnostics/
├── distribution/
├── prediction/
├── results/
├── shared/
└── training/
```

| Componente | Función |
|---|---|
| menu.py | Bucle principal, despacho, captura de errores y entrada instalada. |
| prediction/predict_command.py | Selección e invocación de los cuatro modos de inferencia. |
| prediction/prediction_console.py | Progreso y resumen compacto de predicción. |
| training/train_command.py | Competencia ordinaria y entrada a refinamiento. |
| training/fine_tuning_command.py | Campaña integral especializada del modelo seleccionado. |
| training/refinement_console.py | Adaptador de progreso de la campaña. |
| training/refinement_summary.py | Resumen construido desde evidencia sellada. |
| training/training_summary.py | Presentación común de resultados de entrenamiento. |
| results/results_command.py | Consulta dinámica de documentos, modelos, EDA y pruebas. |
| results/packaging_command.py | Ejecución explícita de empaquetado y limpieza. |
| results/packaging_display.py | Visualización de inventarios, progreso, planes y recibos. |
| distribution/model_release_command.py | Selección de release y solicitud de instalación. |
| distribution/candidate_admin.py | Operaciones administrativas explícitas no interactivas. |
| diagnostics/scientific_lab_command.py | Laboratorio: EDA, preparación, validación y entorno. |
| diagnostics/eda_console.py | Presentación de evidencia descriptiva existente. |
| diagnostics/data_preparation_command.py | Selección de preparación independiente por modelo. |
| diagnostics/model_comparison_command.py | Comparaciones guardadas y escenarios autorizados. |
| diagnostics/m1_targeted_command.py | Acceso al refinamiento focalizado M1 desde el laboratorio. |
| diagnostics/simulations_command.py | Selección de simulaciones científicas. |
| shared/ | Prompts, selección de archivos, presentación y visores. |

## 3. Navegación vigente

```text
1. Realizar predicción
   1. Predicción completa
   2. Demostración integrada automática
   3. Modelo 1 — Predicción de concentración
   4. Modelo 2 — Prospectividad espacial
   0. Volver
2. Entrenar modelos
   1. Entrenamiento
      1. Modelo 1
      2. Modelo 2
      3. Entrenar ambos
      0. Volver
   2. Fine-tuning
      1. Modelo 1
      2. Modelo 2
      3. Ambos modelos (reservado; no ejecuta)
      0. Volver
   0. Volver
3. Métricas y resultados
   1. Visualizar PDF
   2. Visualizar Excel
   3. Métricas y estado de los modelos
   4. Resultados del análisis exploratorio
   5. Resultados de tests y simulaciones
   6. Empaquetado y limpieza
   0. Volver
4. Cargar modelo versionado
5. Laboratorio de diagnóstico
   1. Análisis exploratorio
   2. Preparación y tratamiento de datos
   3. Ejecución de tests y simulaciones
      1. Validación del software
      2. Comparaciones de modelos
      3. Evaluación integral de tratamientos
      0. Volver
   4. Salud y diagnóstico del entorno
   0. Volver
0. Salir
```

La selección de fine-tuning M1 invoca una campaña completa. No existe un submenú que permita elegir pasos internos de ajuste. El control de etapas, referencia y reanudación pertenece al pipeline. El acceso 2 → 2 → 3 indica que todavía no se ejecuta el refinamiento simultáneo.

## 4. Despacho

```mermaid
flowchart TD
    A[Mostrar menú] --> B[Validar opción]
    B --> C{Válida}
    C -->|No| B
    C -->|Sí| D[Comando propietario]
    D --> E{Entrada y prerrequisitos}
    E -->|Cancelación o bloqueo| F[Estado y retorno]
    E -->|Disponibles| G[Servicio de dominio]
    G --> H[Resumen o artefacto]
    H --> F
    F --> A
```

`menu.main` configura raíces y logging, muestra opciones y despacha por selección. `choose` restringe entradas al conjunto admitido. La entrada instalada `run_cli` configura la caché y utiliza el ciclo de vida de Runtime, igual que el lanzador del checkout.

Los comandos pueden devolver False para evitar una pausa duplicada cuando controlan su propia navegación. Una excepción ordinaria se registra con un identificador de error y la ubicación del log; el usuario puede volver a seleccionar una operación. Las interrupciones globales pertenecen a Runtime.

### 4.1. Predicción

Los selectores recogen archivos y entradas explícitas. El comando individual M1 solicita una tabla compatible; M2 resuelve imagen o entrada admitida. La predicción completa prepara la relación de casos y la demostración utiliza sus propios casos versionados. Se delega inferencia al propietario correspondiente y publicación a los servicios de predicción y resultados.

El resumen M1 muestra una vista limitada de la tabla, indicando dónde se encuentra el archivo completo. M2 presenta score, prioridad y aplicabilidad. El modo integrado informa la ruta de su reporte; solicitar al visor abrir un archivo no equivale a regenerarlo.

### 4.2. Entrenamiento

El comando distingue competencia ordinaria y refinamiento. La competencia selecciona M1, M2 o ambos, verifica requisitos y delega preparación, evaluación y ajuste. Fine-tuning utiliza sus referencias verificadas y conserva checkpoints compatibles.

La cancelación antes de iniciar ajustes no debe crear una ejecución científica ficticia. Si se creó una sesión de entrenamiento vacía, se retira únicamente ese registro nuevo bajo el contrato de cancelación. Los logs y evidencias de campañas anteriores permanecen protegidos.

### 4.3. Consulta y mantenimiento

| Selección | Contrato de comportamiento |
|---|---|
| Visualizar PDF/Excel | Resolver el último documento compatible y abrirlo; no iniciar generación. |
| Métricas | Consultar modelo activo y candidatos con su protocolo. |
| EDA | Mostrar manifiesto y tablas existentes, sin nuevo análisis. |
| Tests/simulaciones | Consultar resúmenes e identidades de resultados ya generados. |
| Empaquetado | Delegar selección, mantenimiento y archivo con guardas. |

El catálogo de resultados no debe elegir una versión por una ruta codificada de una campaña anterior. Las métricas de distinto alcance se muestran como tales. Un documento no disponible se comunica como N/D, no se fabrica una evidencia para completar la pantalla.

### 4.4. Laboratorio

El EDA descriptivo puede reutilizar evidencia compatible. Si falta una fuente, se solicita autorización de adquisición en los casos admitidos. Las cohortes congeladas no se reconstruyen implícitamente.

La preparación produce una matriz y diagnóstico sin competir estimadores. Validación del software invoca el runner oficial. Las comparaciones verifican OOF guardados y los manifiestos de escenarios; una generación nueva requiere el flujo de autorización correspondiente. La salud del entorno es un diagnóstico de solo lectura.

## 5. Presentación y progreso

Los adaptadores de consola consumen eventos y estructuras emitidos por el servicio. No calculan resultados a partir del porcentaje de progreso. Se distinguen etapas iniciadas, completadas, bloqueadas, canceladas o fallidas. Los mensajes compactos no sustituyen los registros técnicos de ejecución.

Los informes de cierre identifican run, algoritmo, estado y evidencias. Un candidato seleccionado no implica que se reemplazó el modelo activo. Las advertencias de dominio y diferencias de protocolo no deben ocultarse por conveniencia de formato.

## 6. Límites de integración

| Servicio | Entrada desde CLI | Respuesta |
|---|---|---|
| Runtime | Invocación y necesidad de recursos | Estado de preboot y lifecycle. |
| Modelo | Datos/configuración efectiva y acción | Resultado de entrenamiento o inferencia. |
| Prediction | Selección de entradas y modelos | Evidencia integrada y rutas. |
| Distribution | Release seleccionado | Instalación verificada o error. |
| Results | Consulta o selección autorizada | Manifiestos, planes, recibos y archivos. |
| Experiments/Tools | Alcance de diagnóstico | Informe de operación y advertencias. |

La CLI no modifica directamente registros de candidatos, no borra evidencia científica por un error de operación y no usa una tabla de presentación como entrada de entrenamiento.

## 7. Verificación

| Criterio histórico | Contrato |
|---|---|
| ARQ-001 y ARQ-002 | Consulta dinámica y apertura de evidencias. |
| ARQ-003 | Laboratorio separado de entrenamiento de producción. |
| ARQ-004 | Cancelación sin borrar sesiones ajenas. |
| ARQ-005 y ARQ-006 | Navegación de predicción y contratos de entradas individuales. |
| ARQ-087 y ARQ-108 | Recursos y logging internos sin alterar arbitrariamente la navegación. |

Las pruebas de tests/functional/cli y tests/architecture/contracts verifican despacho, separación de consulta y ejecución, cancelación y contratos de menús. Una prueba de navegación no prueba la validez científica de los artefactos seleccionados.
