## ADDED Requirements

### Requirement: Run discovery
RunStore SHALL scan a runs root, load valid Run manifests and configs, and surface malformed entries
without preventing discovery of valid Runs.

#### Scenario: One malformed directory among valid Runs
- **WHEN** a runs root contains valid Runs and one directory with an invalid manifest
- **THEN** valid Runs are returned and the malformed entry is reported separately

### Requirement: Structured Run queries
RunQuery SHALL filter discovered Runs by experiment fingerprint, tag, status, and dotted
configuration field equality, with filters combined conjunctively.

#### Scenario: Querying completed tagged Runs
- **WHEN** a query specifies a fingerprint, tag, and completed status
- **THEN** only Runs satisfying all specified filters are returned

### Requirement: Structured configuration and provenance differences
Comparison SHALL return field-level scientific/resolved config differences and provenance
differences without relying on domain-specific field names.

#### Scenario: Comparing different workers and one component parameter
- **WHEN** two Runs differ in worker count and a scientific component parameter
- **THEN** CompareResult exposes both differences at their dotted paths

### Requirement: Metric history alignment
Comparison SHALL find metric names shared by all selected Runs and align their records by the
available step, epoch, and split coordinates without assuming metric semantics.

#### Scenario: Comparing a shared custom metric
- **WHEN** selected Runs log the same metric at partially overlapping steps
- **THEN** CompareResult contains each Run history and the common coordinate alignment

### Requirement: Artifact intersection
Comparison SHALL report artifact `(name, kind)` keys common to all selected Runs and preserve each
Run's matching records.

#### Scenario: Finding shared diagnostic artifacts
- **WHEN** selected Runs each register an artifact with the same name and kind
- **THEN** CompareResult exposes that common key and every corresponding record

### Requirement: Visualization-neutral result
CompareResult SHALL be serializable and SHALL NOT select winners, generate task-specific plots, or
interpret metric direction.

#### Scenario: Building a future visualization
- **WHEN** a visualization layer consumes CompareResult
- **THEN** it can use normalized config, metric, artifact, metadata, and provenance data without
  framework changes
