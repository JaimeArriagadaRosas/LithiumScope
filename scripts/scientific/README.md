# Scientific script paths

The audit and benchmark entrypoints have moved into responsibility-based subdirectories. See the [complete script index](../README.md). Run from the project root with the installed environment. Existing CLI arguments are retained; internal references and root resolution follow the new layout. Old direct filesystem commands must use the new path; archived evidence retains original paths. No global import hook is installed.

| Previous path | Current path |
|---|---|
| `scripts/scientific/audit_historical_m2_checkpoints.py` | `scripts/scientific/model_2/audits/audit_historical_m2_checkpoints.py` |
| `scripts/scientific/audit_historical_m2_competitions.py` | `scripts/scientific/model_2/audits/audit_historical_m2_competitions.py` |
| `scripts/scientific/audit_historical_optuna.py` | `scripts/scientific/shared/audit_historical_optuna.py` |
| `scripts/scientific/audit_m1_extreme_provenance.py` | `scripts/scientific/model_1/audit_m1_extreme_provenance.py` |
| `scripts/scientific/audit_m1_high_lithium.py` | `scripts/scientific/model_1/audit_m1_high_lithium.py` |
| `scripts/scientific/audit_m1_historical_extremes.py` | `scripts/scientific/model_1/audit_m1_historical_extremes.py` |
| `scripts/scientific/audit_m1_preprocessing_contract.py` | `scripts/scientific/model_1/audit_m1_preprocessing_contract.py` |
| `scripts/scientific/audit_m1_source_reconciliation.py` | `scripts/scientific/model_1/audit_m1_source_reconciliation.py` |
| `scripts/scientific/audit_m1_spatial_training_contract.py` | `scripts/scientific/model_1/audit_m1_spatial_training_contract.py` |
| `scripts/scientific/audit_m1_statistical_baselines.py` | `scripts/scientific/model_1/audit_m1_statistical_baselines.py` |
| `scripts/scientific/audit_m2_physical_v5.py` | `scripts/scientific/model_2/audits/audit_m2_physical_v5.py` |
| `scripts/scientific/audit_m2_v4_inference_parity.py` | `scripts/scientific/model_2/audits/audit_m2_v4_inference_parity.py` |
| `scripts/scientific/benchmark_acceleration.py` | `scripts/benchmarks/benchmark_acceleration.py` |
| `scripts/scientific/benchmark_pipeline_resources.py` | `scripts/benchmarks/benchmark_pipeline_resources.py` |
| `scripts/scientific/benchmark_resource_policy.py` | `scripts/benchmarks/benchmark_resource_policy.py` |

### Destinos canonicos de auditorias

Las auditorias que reciben --output mantienen el argumento explicito. Para las auditorias historicas utilizar los destinos canonicos siguientes; no reutilizar una carpeta con evidencia congelada sin una revision previa.

| Identidad historica | Destino canonico |
| --- | --- |
| historical_inference_parity_reorganization | results/diagnostics/inference/historical_parity |
| grouped_learning_curve_preflight | results/diagnostics/training/learning_curves/preflight |
| historical_learning_curve_audit | results/diagnostics/training/learning_curves/historical |
| historical_optuna_audit | results/diagnostics/training/optuna |
| resource_policy_benchmark | results/diagnostics/resources/benchmark |
| georoc_source_contract | results/model_1/diagnostics/data_quality/georoc |
| m1_source_reconciliation | results/model_1/diagnostics/data_quality/source_reconciliation |
| m1_extreme_provenance | results/model_1/diagnostics/data_quality/extreme_provenance |
| m1_preprocessing_contract | results/model_1/diagnostics/preprocessing |
| m1_spatial_training_contract | results/model_1/diagnostics/spatial_validation |
| m1_high_lithium_audit | results/model_1/diagnostics/performance/high_lithium |
| m1_historical_extremes | results/model_1/diagnostics/performance/extreme_errors |
| m1_statistical_baselines | results/model_1/diagnostics/performance/baselines |
| m1_coordinate_lineage_eda | results/model_1/eda/coordinate_lineage |
| historical_m2_checkpoints_verified | results/model_2/diagnostics/training/checkpoints |
| historical_m2_competition_audit | results/model_2/diagnostics/training/competition |
| m2_physical_v5_706_precision | results/model_2/diagnostics/representation/physical_features |
| m2_v4_full_inference_parity | results/model_2/diagnostics/inference/parity |

Historical inference parity uses the consolidated manifest, workbooks and imagery metadata in results/diagnostics/inference/historical_parity. Model and image bytes are resolved from verified local references. Workbooks preserve original CSV strings and are reconstructed temporarily for verification; they are not training inputs.
