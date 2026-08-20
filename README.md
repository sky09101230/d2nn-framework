# D2NN Framework

D2NN Framework is a research code and experiment organization framework. It does not implement a
scientific method for you. It gives project-owned datasets, optical components, objectives, metrics,
and training protocols stable places and stable contracts, then records their Experiments and Runs
in a uniform form.

The central model is:

```text
Component = a project-owned scientific implementation
Experiment = named components + scientific / execution / recording configuration
Run        = one real execution of an Experiment
```

Changing a dataset, propagation algorithm, task, or paper must not require changing Framework Core.

## What Core owns

- semantic contracts such as `Sample`, `Field`, `OutputBundle`, and `MetricRecord`;
- component interfaces and generic `OpticalSystem` composition;
- project-local registry and configuration composition;
- `ExperimentSpec` and scientific experiment fingerprints;
- uniform Run persistence, concrete component-resolution provenance, discovery, query, and
  domain-separated comparison;
- the directory contract in [`project_template/`](project_template/README.md).

Core intentionally contains no concrete dataset, propagation, modulation, task readout, objective,
metric, optimizer, scheduler, or paper-specific training recipe.

## Repository map

```text
src/d2nn/contracts/    stable semantic and component contracts
src/d2nn/runtime/      registry, composition, engine, and hooks
src/d2nn/experiment/   ExperimentSpec, Run, stores, queries, and compare
src/d2nn/config/       schema, composition, resolution, and validation
project_template/      layout for a real research project
docs/                  product boundary and serialized-format documentation
```

Start with:

- [Architecture](docs/ARCHITECTURE.md)
- [Framework boundary](docs/FRAMEWORK_BOUNDARY.md)
- [Project structure](docs/PROJECT_STRUCTURE.md)
- [Experiment model](docs/EXPERIMENT_MODEL.md)
- [Run format](docs/RUN_FORMAT.md)

## Development verification

```powershell
python -m pip install -e ".[dev]" --no-deps
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m compileall -q src tests
```

The automated suite uses only dummy project-local components. It downloads no dataset, requires no
CUDA device, and makes no benchmark claim.
