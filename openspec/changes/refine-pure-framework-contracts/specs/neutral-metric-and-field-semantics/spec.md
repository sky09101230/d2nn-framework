## ADDED Requirements

### Requirement: Metric implementation lifecycle is open
Framework Core SHALL NOT require every metric implementation to accept one sample and one output or
to compute immediately. Projects SHALL be free to create `MetricRecord` values from sample-, batch-,
epoch-, dataset-, or externally scoped evaluation.

#### Scenario: Dataset-level metric implementation
- **WHEN** a project metric accumulates batches and emits a scalar record only at dataset completion
- **THEN** it can use the Core metric extension point without implementing a sample-output method

### Requirement: Scalar metric persistence remains stable
`MetricRecord` and `MetricCollection` SHALL remain the Framework Core contract for arbitrary named,
finite scalar observations with coordinates, timestamp, and JSON-compatible metadata.

#### Scenario: Persisting a dataset-level result
- **WHEN** a project appends the final scalar value as a `MetricRecord`
- **THEN** `MetricCollection` stores and reloads it without knowing its computation lifecycle

### Requirement: Sampled intensity sum is explicit
`Field` SHALL expose an explicitly named unweighted sampled-intensity sum and SHALL NOT describe that
quantity as strict physical power.

#### Scenario: Summing four unit-intensity samples
- **WHEN** a Field contains four unit-intensity spatial samples
- **THEN** its sampled-intensity sum is four independent of sample spacing

### Requirement: Area-integrated intensity includes spacing
`Field` SHALL expose area-integrated intensity that multiplies the sampled-intensity sum by `dy * dx`
and SHALL document that conversion to physical watts remains project- and normalization-dependent.

#### Scenario: Integrating non-unit sample area
- **WHEN** four unit-intensity samples have spacing `(2, 3)`
- **THEN** area-integrated intensity is twenty-four
