# Canonical configuration and execution relocation

Legacy import paths intentionally resolve to the same module object so historical imports and monkeypatch targets remain functional. No duplicated implementations. New canonical locations:

- `lithiumscope.core.config_schema` → `lithiumscope.core.configuration.schema`
- `lithiumscope.core.config` → `lithiumscope.core.configuration.loading`
- `lithiumscope.core.checkpoints` → `lithiumscope.core.execution.checkpoints`
- `lithiumscope.core.run_context` → `lithiumscope.core.execution.context`
- `lithiumscope.core.run_resume` → `lithiumscope.core.execution.resume`
- `lithiumscope.core.experiment_tracker` → `lithiumscope.core.execution.tracker`
- `lithiumscope.core.code_size_audit` → `lithiumscope.tools.inspection.code_size`

Execution and tests pending local validation. No scientific acceptance criterion is closed by relocation alone.

## Current canonical layout - 2026-12-02

The earlier compatibility modules described above have been retired after their
source, script and test consumers were migrated. Core retains only its shared
root contracts (exceptions, paths and states) and the six canonical packages.
The scientific package now contains data, evaluation, optimization and
integration subpackages, plus json_reports. The reproducibility package
separates hashes, evaluation identity, cache layout, runtime fingerprint and
seeding. Its public functions remain available at the package boundary.

The visualization implementation resides in core/presentation/visualization.py.
Resource management and device detection remain in resources; the code-size
audit remains in tools/inspection/code_size.py. The module relocation catalog
records retired import paths without runtime shims.

The scientific signature inventory uses canonical implementation paths.
Existing evidence and stored signatures are not rewritten. A checkout with a
different source fingerprint must not resume checkpoints under the old
signature; historical reproduction uses the corresponding recorded Git commit.
No changes to training algorithms, scientific configurations or release
artifacts are implied by these moves.
