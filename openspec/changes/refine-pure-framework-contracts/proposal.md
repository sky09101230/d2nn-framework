## Why

The first pure-core refactor still encodes a single-pipeline experiment shape and mixes scientific
identity with output policy. Framework Core needs a smaller, more durable contract that can describe
multi-component D2NN research while keeping execution, recording, and implementation provenance
separate.

## What Changes

- **BREAKING** Replace fixed `ExperimentSpec` component slots with an arbitrary named component
  collection while retaining `TaskModel` as a convenience for ordinary single-pipeline tasks.
- **BREAKING** Serialize experiment configuration into explicit `scientific`, `execution`, and
  `recording` domains; derive the experiment fingerprint from `scientific` only.
- **BREAKING** Split `CompareResult` configuration differences by those three domains and expose
  shared metrics and artifacts explicitly.
- Relax `Metric` into a lifecycle-neutral project extension point while keeping `MetricRecord` and
  `MetricCollection` as the Core persistence contract.
- Record the concrete source, module, class/qualname, and registry name for resolved components in
  Run provenance.
- **BREAKING** Replace the misleading unweighted `Field.power()` name with explicit sampled and
  area-integrated intensity operations.
- Add a project-owned `visualization/` package to the research project template; phase, field,
  curve, and comparison plotting remain outside Framework Core.
- Update Framework/Core documentation, OpenSpec requirements, and dummy-only contract tests.

All changes belong to **Framework** contracts and the **Research Project** template boundary. No
concrete **Research Project**, future **Components**, or future **Skill** implementation is added.

## Capabilities

### New Capabilities

- `flexible-experiment-contracts`: Named components, three-domain configuration, and scientific-only
  experiment identity.
- `run-comparison-and-resolution-provenance`: Domain-separated comparison and concrete component
  resolution provenance.
- `neutral-metric-and-field-semantics`: Lifecycle-neutral metrics and non-misleading Field intensity
  aggregation semantics.
- `project-visualization-boundary`: Project-local visualization ownership and template placement.

### Modified Capabilities

None. The preceding pure-core requirements remain in an unarchived change, so these refinements are
tracked as new delta capabilities rather than rewriting completed change history.

## Impact

Public `ExperimentSpec`, `CompareResult`, `Metric`, `Field`, registry resolution metadata, and the
serialized Run provenance layout change. Experiment construction and tests must migrate to named
components and three configuration domains. Run discovery remains filesystem-based, and no new
runtime dependency or scientific implementation is introduced.
