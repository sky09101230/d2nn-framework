## ADDED Requirements

### Requirement: Stable Run directory format
Run SHALL persist `experiment.yaml`, `resolved_config.yaml`, `manifest.json`, `metrics/`,
`checkpoints/`, `artifacts/`, and `provenance/` under a unique managed directory without overwriting
an existing Run.

#### Scenario: Creating a Run
- **WHEN** RunStore creates a Run from an ExperimentSpec and resolved configuration
- **THEN** every required container exists and records both run ID and experiment fingerprint

### Requirement: Explicit Run lifecycle
Run SHALL support created, running, completed, and failed states with timestamps and SHALL reject
invalid terminal-state transitions.

#### Scenario: Completing an active Run
- **WHEN** an active Run is completed with a JSON-compatible summary
- **THEN** its manifest records completed status and an end timestamp and its summary is readable

### Requirement: Open metric records
MetricRecord and MetricCollection SHALL support arbitrary non-empty metric names, finite scalar
values, step, optional epoch/split, timestamp, and JSON-compatible metadata without enumerating
metric kinds.

#### Scenario: Logging a project-defined metric
- **WHEN** a project logs a finite metric named `custom_coherence_score`
- **THEN** the record is appended and can be loaded without Core knowing its semantics

### Requirement: Open artifact records
ArtifactRecord and ArtifactStore SHALL support arbitrary non-empty name and kind values plus path,
optional step/split/producer, timestamp, and JSON-compatible metadata without enumerating kinds.

#### Scenario: Registering a hologram artifact
- **WHEN** a project registers an existing managed file with kind `hologram`
- **THEN** the artifact index preserves the project-defined kind and provenance fields

### Requirement: Generic checkpoint container
Run SHALL provide a managed checkpoints directory but SHALL NOT prescribe model classes, optimizer
counts, or a serialization format.

#### Scenario: Project-owned checkpoint serialization
- **WHEN** a project writes its own multi-component checkpoint into the managed directory
- **THEN** Framework Core does not require a single model or optimizer state schema

### Requirement: Execution provenance
Run creation SHALL record framework version, command, Git state, Python/dependency environment,
system/device data, and resolved execution configuration as provenance separate from scientific
identity.

#### Scenario: Inspecting machine differences
- **WHEN** two Runs of one Experiment execute on different systems
- **THEN** their shared fingerprint and differing provenance are both recoverable
