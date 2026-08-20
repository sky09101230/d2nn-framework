## ADDED Requirements

### Requirement: Domain-separated Run comparison
`CompareResult` SHALL expose scientific, execution, recording, and provenance differences as four
separate field-level collections.

#### Scenario: Comparing protocol, worker, and retention changes
- **WHEN** selected Runs differ in one scientific parameter, worker count, and artifact retention
- **THEN** each dotted path appears only in its corresponding difference collection

### Requirement: Explicit shared comparison data
`CompareResult` SHALL expose metric names and artifact keys shared by all selected Runs as
`shared_metrics` and `shared_artifacts` without selecting winners or metric direction.

#### Scenario: Comparing partially overlapping records
- **WHEN** selected Runs share one metric and one artifact kind but also contain Run-local records
- **THEN** only the intersections appear in the shared collections

### Requirement: Concrete component resolution provenance
Successful registry resolution SHALL preserve the config path, registry category and name,
registration source, and the resolved object's module, class name, and qualified class name.

#### Scenario: Stable name resolves after a module move
- **WHEN** a project resolves a stable registry name to a class in its current module
- **THEN** the resolution manifest identifies both the stable name and the current concrete class

### Requirement: Run component provenance file
Every created Run SHALL contain `provenance/components.json` and reference it from the Run manifest.
The file SHALL contain the supplied component resolution manifest or an empty mapping when no
component has yet been resolved.

#### Scenario: Recording resolved dummy components
- **WHEN** a project creates components through registries and supplies the resolution manifest to
  `RunStore`
- **THEN** loading Run provenance recovers the actual module, class/qualname, source, and registry name
