# Implementation Handoff

## Outcome

The repository now presents a pure D2NN research code and experiment organization framework. Core
defines contracts and generic mechanisms; concrete science belongs to a research project. The
prototype remains recoverable at commit `3037b45` and in its completed historical OpenSpec change.

## Removed from Framework Core

- MNIST/torchvision data provider and configuration.
- Amplitude encoding and sqrt-intensity mapping.
- Angular-spectrum propagation and phase-only modulation.
- Region classification readout, classification objective, and Accuracy.
- Hard-coded Adam/SGD construction and the supervised single-optimizer recipe/trainer.
- Fixed artifact kind enumeration and Torch model/optimizer checkpoint schema.
- The real-MNIST example and prototype-specific integration tests.

## Moved or Redesigned

- `Field` moved to `d2nn.contracts.field` while retaining dataclass-over-complex-Tensor semantics.
- Generic component interfaces moved under `d2nn.contracts`.
- `OpticalSystem`, optional `TaskModel`, Registry, hooks, and neutral Engine moved under
  `d2nn.runtime`.
- Configuration now composes project-owned groups and resolves explicit registry names without
  Core defaults or public `_target_` paths.
- Full-config hashing became a scientific-only Experiment fingerprint plus an independent Run ID.
- Run persistence now uses open MetricRecord/ArtifactRecord indexes, generic checkpoints, discovery,
  query, and visualization-neutral comparison.

## Added

- Explicit `ComponentSpec`, `OptimizerSpec`, `SchedulerSpec`, `TrainingSpec`, and `ExperimentSpec`.
- `Run`, `RunStore`, `RunQuery`, malformed-entry reporting, and provenance collection.
- Metric history alignment, config/provenance diff, artifact intersection, and `CompareResult`.
- A project template with grouped configs and project-local component locations.
- Architecture, boundary, project structure, Experiment model, and Run format documentation.
- A framework-only suite using dummy project components.

## Verified

- `python -m pytest -q` -> `46 passed`.
- `python -m ruff check .` -> all checks passed.
- `python -m ruff format --check .` -> 43 files already formatted.
- `python -m mypy src` -> no issues in 33 source files.
- `python -m compileall -q src tests project_template/src` -> passed.
- `git diff --check` -> passed.
- Boundary scan/tests found no concrete prototype implementations in `src/d2nn`; tests import no
  dataset package, download no data, and require no CUDA device.
- Wheel build with `pip wheel --no-deps --no-build-isolation --no-cache-dir` succeeded as
  `d2nn_framework-0.1.0-py3-none-any.whl`; an isolated target install imported version `0.1.0` from
  the temporary installation directory rather than the repository.
- `openspec validate --all --strict --no-interactive` -> `2 passed, 0 failed`.
- `codegraph sync .` completed; status -> 46 files, 522 nodes, 1,296 edges, index up to date.
- CodeGraph review traced `RunStore.create -> experiment_fingerprint -> scientific_payload` and the
  Registry/OpticalSystem/RuntimeContext/Engine paths.

## Environment Notes

- The first wheel attempt used pip's user cache and was denied by the sandbox; that attempt did not
  produce a wheel and was not counted. The explicit no-cache rerun completed and asserted the
  installed import path.
- Validation used the available Python/PyTorch CPU environment; no real dataset or GPU experiment
  was executed because those are no longer Framework Core acceptance criteria.

## Open Contracts

- Concurrent multi-process JSONL metric/artifact writers do not yet have locking or a database
  backend.
- Checkpoint contents remain fully project-owned; a future typed checkpoint record may be useful.
- Evaluation currently remains policy plus project runtime behavior rather than a separate recipe
  contract.
- The fixed scientific identity payload needs validation against a real migrated research project
  before any long-term compatibility promise.
