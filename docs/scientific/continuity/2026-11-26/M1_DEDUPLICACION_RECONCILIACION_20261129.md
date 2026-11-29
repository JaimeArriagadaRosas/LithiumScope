# M1 — deduplicación y reconciliación de fuentes (B11)

Intervención 2, 29/11/2026. Afecta al productor común de integración para futuras reconstrucciones y entrenamientos completos. Preservar datos/modelos históricos. No regenerar fuente congelada ni iniciar ajustes.

## Cotejo de Mamani histórico

Entrada original cp1252 SHA-256 8aa9c04aa5ad3837ae70bc0e9f9c1e37b4012f0e293e47c1ffe855ee13c56d7a (1788 filas, 101 campos). Combinado congelado SHA-256 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94, 1779 filas Mamani. Se reproduce clave histórica por muestra y coordenadas a cinco decimales únicamente para localizar candidatos; comparación de los 101 campos, igualdad textual o equivalencia numérica con rtol/atol 1e-12, preservando ausencia vs cero. 1779/1779 filas integradas tienen al menos un candidato equivalente, dos de ellas tienen dos candidatos idénticos, 1777 coincidencias únicas. Siete registros crudos sin representación equivalente: posiciones 463, 737, 738, 739, 743, 744 y 816 (base cero). Dos repeticiones idénticas adicionales explican las nueve filas menos, sin poder asignar individualmente cuál copia idéntica se conservó. La fila 463 DBF 03-11 es la única de las siete con Li informado (21.9 ppm; su pareja tiene mismo Li pero 23 campos distintos). Las seis restantes no informan Li. Revisar réplicas, referencia y diferencias, no recuperar automáticamente como muestras independientes. No se certifica equivalencia al OASIS oficial.

El audit histórico de integración registra 4787 -> 4765 (22 filas retiradas: nueve Mamani y trece GEOROC); usaba clave coalescida y coordenadas redondeadas, no comparación completa. El productor vigente ya exige igualdad de valores/ausencia y coordenadas exactas, pero agrupaba por muestra y coordenadas sin fuente. Las pruebas previas incluso esperaban eliminación entre dos entradas sin procedencia. Esa expectativa no es compatible con la identidad física no certificada. Nuevo criterio: agrupar solo dentro de source_dataset conocido y mismo alcance source_file cuando disponible; retener fuentes desconocidas, distintos archivos, distintos orígenes y conflictos. No deduplicar automáticamente entre fuentes. Es una defensa conservadora de integración, no certificación de independencia; revisar publicaciones y réplicas, posibles solapamientos entre GEOROC/Mamani, y agrupar correlaciones para futuras particiones. No modificar los registros históricos ni alterar modelos desplegados.

## Implementación

ff84b10: regla común en datasets/harmonization/deduplication.py, pruebas de conflicto y nuevas expectativas de alcance. Diagnóstico model_1/diagnostics/mamani_reconciliation.py de solo lectura con hashes de fuentes, comparación de campos y tabla por posición original y fila combinada. Dos pruebas nuevas de reconciliación, dos de alcance y actualización explícita de casos anteriores. Los resultados de análisis directo de archivos adjuntos están confirmados; pruebas y módulo integrado en Windows pendientes. El cambio de productor se aplica en reconstrucciones no congeladas; el dataset activo sigue protegido por SHA y no se reconstruye. Debe comprobarse el conjunto de consumidores y suite integral antes de liberar el contrato común. Aún no se han recuperado filas, resuelto réplicas ni realizado una nueva campaña.

Desde raíz:
```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/unit/data/test_dataset_harmonization.py tests/unit/data/test_harmonization_conflicts.py tests/scientific/refinement/test_m1_mamani_reconciliation.py -q
python -m lithiumscope.model_1.diagnostics.mamani_reconciliation
```
Enviar carpeta results/model_1/diagnostics/mamani_reconciliation/audit_<id>. Después revisar identidad de observaciones GEOROC y solapamiento entre fuentes y avanzar a clasificación de litologías. Consolidación, QC y censura, lectura CSV y consumidores pendientes. Sin nuevos fits.
