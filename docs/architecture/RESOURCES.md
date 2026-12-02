# Resources

## 1. Responsabilidad

Resources centraliza detección, compatibilidad, planificación y monitorización de recursos computacionales. Su política limita CPU, memoria, VRAM y concurrencia según el trabajo solicitado. No selecciona modelos ni cambia métricas, particiones o presupuesto científico para acelerar una campaña.

## 2. Organización

```text
resources/
├── detection/
├── compatibility/
├── allocation/
├── monitoring/
├── manager.py
└── plan_evidence.py
```

| Área | Componentes y responsabilidades |
|---|---|
| detection/host.py | Inventario de CPU, afinidad, memoria y dispositivos; ausencia de evidencia queda como desconocida. |
| detection/device.py | Selección de acelerador compatible y fallback CPU. |
| compatibility/backends.py | Pruebas pequeñas de backend XGBoost/CatBoost y parámetros de dispositivo. |
| allocation/policy.py | ResourcePolicy, Workload, ResourcePlan y cálculo de presupuesto. |
| allocation/estimates.py | Estimar demanda de fit; no afirmar pico exacto medido. |
| allocation/runtime.py | Límites de workers, caché SVM y threads nativos. |
| allocation/scheduler.py | Ondas de procesos independientes con concurrencia limitada. |
| allocation/competition_workers.py | Competencia opt-in con resultados locales verificados. |
| allocation/optimization_parallel.py | Trabajo independiente serializable y acotado de optimización. |
| monitoring/sampler.py | Muestreo de host y árbol de procesos. |
| monitoring/monitor.py | Evidencia por operación con escritor único. |
| monitoring/acceleration_benchmark.py / pipeline_benchmark.py | Benchmarks sintéticos, sin datos de producción. |
| manager.py | Interfaz central de política, planificación y contextos. |
| plan_evidence.py | Evidencia de planes por candidato y conservación histórica. |

## 3. Detección y compatibilidad

Detectar una GPU NVIDIA o una bandera CUDA no basta. El backend debe ser utilizable por el estimador correspondiente. Se registran pruebas de disponibilidad y motivos de fallback. CPU es un camino válido; no se promete aceleración para todo algoritmo.

Los datos de memoria o dispositivo que no pueden obtenerse se conservan como desconocidos. No se rellenan con capacidades nominales para justificar concurrencia.

## 4. Planificación

La configuración de resources.yaml construye ResourcePolicy. Workload indica número de tareas, estimaciones de RAM/VRAM por tarea y requisito de GPU. ResourcePlan devuelve presupuesto de CPU, tareas concurrentes, threads por tarea, presupuestos de memoria e índice de GPU cuando procede.

El cálculo de CPU emplea los hilos disponibles del host, fracción máxima y mínimo configurado:

```text
cpu = min(hilos_disponibles, max(minimum_workers,
          floor(hilos_disponibles * max_cpu_fraction), 1))
paralelas = min(cpu, max_parallel_tasks, tareas)
threads_por_tarea = max(1, floor(cpu / paralelas))
```

La concurrencia se reduce según RAM disponible y demanda estimada. Si la RAM no puede estimarse, se restringe la concurrencia cuando existe una demanda declarada. Si no cabe una tarea, se bloquea. Para GPU se exige disponibilidad de VRAM y se elige un dispositivo elegible; la política evita concurrencia GPU implícita sin scheduling multidevice.

Las estimaciones son conservadoras y no equivalen a medición de memoria máxima real. La monitorización permite contrastar posteriormente el plan.

## 5. Niveles de paralelismo

| Nivel | Contrato |
|---|---|
| estimator | Threads del estimador dentro del presupuesto. |
| algorithm | Familias independientes, sin multiplicación implícita de workers internos. |
| inner_fold | Cálculos interiores independientes según política autorizada. |
| trial_batch | Evaluación batched explícita; el padre conserva orden y almacenamiento del estudio. |

El objetivo es evitar paralelismo anidado no controlado: N procesos externos con N workers internos pueden saturar CPU y RAM. Los contextos de threads nativos y límites de estimadores se aplican al ajuste correspondiente. Una operación que cambia su nivel de paralelismo debe conservar el protocolo y la identidad pertinente.

```mermaid
flowchart TD
    A[Trabajo declarado] --> B[Inventario del host]
    B --> C[Política de recursos]
    C --> D[Estimación y plan]
    D --> E{Cabe en presupuesto}
    E -->|No| F[Bloqueo o ejecución compatible]
    E -->|Sí| G[Contexto de ajuste]
    G --> H[Monitorización]
    H --> I[Plan y evidencia]
```

## 6. Monitorización y evidencia

Cada operación intensiva puede registrar muestras de CPU, RAM, GPU/VRAM cuando están disponibles, duración y árbol de procesos. La medición por intervalo evita interpretar una lectura inicial fría de CPU como utilización real. Los archivos de recursos pertenecen a la operación identificada y no compiten por un escritor global.

Los benchmarks sintéticos comparan alternativas de ejecución bajo trabajo controlado. No deben cargar pesos productivos ni adquirir datos reales para medir rendimiento. Un tiempo mejor en un benchmark no prueba mejora científica ni eficiencia en cualquier hardware.

## 7. Límites y pruebas

Resources no modifica la configuración científica ni decide elegibilidad. Runtime utiliza detección durante preboot; los modelos consumen planes y límites; Core registra contexto; los adaptadores de algoritmos resuelven requisitos particulares. Las políticas, estimaciones y resultados deben distinguirse.

ARQ-077 a ARQ-085 y ARQ-088 sustentan detección, asignación, monitorización, concurrencia y reproducibilidad; ARQ-103 vincula observabilidad con logs. Las pruebas de tests/performance y de infraestructura comprueban planes acotados, compatibilidad y ausencia de cambios en resultados científicos de fixtures.
