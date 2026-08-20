## Why

The prototype proves a concrete MNIST D2NN pipeline, but that product shape makes framework code
own datasets, optical algorithms, task metrics, optimizer construction, and supervised training.
The repository must instead become a stable organization and experiment-recording core that
remains valid when every scientific component and task is replaced.

## What Changes

- **BREAKING** Remove all concrete datasets, encoders, propagation algorithms, modulators,
  readouts, objectives, metrics, optimizers, schedulers, and training recipes from Framework Core.
- **BREAKING** Replace the model-centric builder and single-optimizer training step with explicit
  Component, Experiment, and Run boundaries plus a neutral runtime lifecycle.
- Reorganize reusable contracts under `d2nn.contracts`, composition/runtime services under
  `d2nn.runtime`, experiment records under `d2nn.experiment`, and schema/composition under
  `d2nn.config`.
- Define `ExperimentSpec` with separate scientific and execution configuration, and derive an
  `experiment_fingerprint` only from scientific identity while keeping each execution's `run_id`
  distinct.
- Define open `MetricRecord`, `MetricCollection`, `ArtifactRecord`, and `ArtifactStore` contracts
  without enumerating scientific metric or artifact kinds.
- Implement Run lifecycle persistence, provenance, discovery, structured query, config diff,
  metric alignment, artifact intersection, and multi-Run comparison.
- Add a `project_template/` that gives project-local datasets, components, experiments, scripts,
  tests, and runs stable locations without requiring Framework Core edits.
- Replace prototype-specific tests with dummy/mock components that validate only framework
  contracts and extension mechanisms.
- Rewrite architecture and boundary documentation so the repository visibly represents a D2NN
  research organization framework rather than an MNIST library.

## Capabilities

### New Capabilities

- `framework-boundary-and-project-structure`: Defines the pure-Core exclusion boundary, package
  responsibilities, and research-project template.
- `component-contracts-and-runtime`: Defines generic data/field/component/training contracts,
  ordered optical composition, registry, engine context, and hooks without concrete science.
- `experiment-spec-and-identity`: Defines ExperimentSpec, scientific versus execution config, and
  deterministic experiment fingerprints independent of machine-local execution values.
- `run-records-and-artifacts`: Defines Run lifecycle, directory format, provenance, open metric
  records, open artifact records, and managed persistence.
- `run-discovery-query-and-compare`: Defines RunStore discovery, RunQuery filtering, config/provenance
  diff, metric-history alignment, artifact intersection, and structured CompareResult.
- `composable-project-configuration`: Defines project-owned grouped configuration, schema validation,
  composition, resolution, and registry-based component references without Python `_target_` APIs.

### Modified Capabilities

None. The prototype specs remain historical change artifacts; this change establishes replacement
capabilities for the unpublished pure-framework contract.

## Impact

- Public Python APIs and repository layout change incompatibly; there is no released compatibility
  promise, and the prototype remains recoverable from Git history.
- `torch` and `omegaconf` remain implementation dependencies, while the optional `torchvision`/MNIST
  dependency and every concrete research implementation are removed.
- Existing prototype tests, config, and example are deleted or rewritten around project-local dummy
  components.
- Future research projects provide their own algorithms and task logic, register them locally, and
  gain uniform Experiment, Run, query, and comparison behavior without editing `src/d2nn`.
