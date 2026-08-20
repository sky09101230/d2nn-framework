## 1. Experiment configuration and identity

- [x] 1.1 Replace fixed `ExperimentSpec` slots with validated arbitrary named components
- [x] 1.2 Serialize and load explicit scientific, execution, and recording domains
- [x] 1.3 Keep fingerprinting scientific-only and update configuration validation
- [x] 1.4 Update dummy experiment fixtures and identity/round-trip tests

## 2. Comparison and metric contracts

- [x] 2.1 Split CompareResult differences by configuration domain
- [x] 2.2 Rename metric and artifact intersections to shared collections
- [x] 2.3 Relax Metric into a lifecycle-neutral extension point
- [x] 2.4 Add dummy-only tests for dataset-level metric compatibility and comparison structure

## 3. Resolution provenance and Field semantics

- [x] 3.1 Capture actual module, class/qualname, source, category, name, and path after registry resolution
- [x] 3.2 Persist and load `provenance/components.json` for every Run
- [x] 3.3 Replace `Field.power()` with sampled and area-integrated intensity methods
- [x] 3.4 Add dummy-only registry provenance, Run provenance, and Field semantic tests

## 4. Project boundary and documentation

- [x] 4.1 Add the project-local visualization package to the template and boundary tests
- [x] 4.2 Update architecture, experiment model, project structure, Run format, and boundary docs
- [x] 4.3 Audit source and tests to exclude concrete datasets, propagation algorithms, task metrics, and optimizers

## 5. Validation and delivery

- [x] 5.1 Run pytest, Ruff, mypy, compileall, and strict OpenSpec validation
- [x] 5.2 Inspect final staged diff, commit logical phases, and push `refactor/pure-framework-core`
