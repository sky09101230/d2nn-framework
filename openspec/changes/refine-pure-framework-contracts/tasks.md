## 1. Experiment configuration and identity

- [ ] 1.1 Replace fixed `ExperimentSpec` slots with validated arbitrary named components
- [ ] 1.2 Serialize and load explicit scientific, execution, and recording domains
- [ ] 1.3 Keep fingerprinting scientific-only and update configuration validation
- [ ] 1.4 Update dummy experiment fixtures and identity/round-trip tests

## 2. Comparison and metric contracts

- [ ] 2.1 Split CompareResult differences by configuration domain
- [ ] 2.2 Rename metric and artifact intersections to shared collections
- [ ] 2.3 Relax Metric into a lifecycle-neutral extension point
- [ ] 2.4 Add dummy-only tests for dataset-level metric compatibility and comparison structure

## 3. Resolution provenance and Field semantics

- [ ] 3.1 Capture actual module, class/qualname, source, category, name, and path after registry resolution
- [ ] 3.2 Persist and load `provenance/components.json` for every Run
- [ ] 3.3 Replace `Field.power()` with sampled and area-integrated intensity methods
- [ ] 3.4 Add dummy-only registry provenance, Run provenance, and Field semantic tests

## 4. Project boundary and documentation

- [ ] 4.1 Add the project-local visualization package to the template and boundary tests
- [ ] 4.2 Update architecture, experiment model, project structure, Run format, and boundary docs
- [ ] 4.3 Audit source and tests to exclude concrete datasets, propagation algorithms, task metrics, and optimizers

## 5. Validation and delivery

- [ ] 5.1 Run pytest, Ruff, mypy, compileall, and strict OpenSpec validation
- [ ] 5.2 Inspect final staged diff, commit logical phases, and push `refactor/pure-framework-core`
