## ADDED Requirements

### Requirement: Project-owned grouped configuration
The framework SHALL support project configuration groups for data, encoder, propagation,
modulation, system, readout, objective, metric, optimizer, scheduler, recipe, and experiment without
shipping concrete options for those groups.

#### Scenario: Composing local component choices
- **WHEN** an experiment config selects project-owned options from multiple groups
- **THEN** the composer merges them into one resolved configuration in deterministic order

### Requirement: Explicit override precedence
Configuration composition SHALL apply selected fragments before experiment values and dot-list
overrides last, producing a fully resolved plain mapping.

#### Scenario: Overriding one nested value
- **WHEN** a dot-list override changes a nested execution value
- **THEN** the resolved mapping contains the override while retaining unrelated composed values

### Requirement: Schema validation before execution
The config system SHALL validate required ExperimentSpec structure, component references, policy
mappings, and scientific/execution boundaries before runtime construction.

#### Scenario: Missing component type
- **WHEN** a component configuration lacks a non-empty registered type
- **THEN** validation fails with the configuration path before any component is constructed

### Requirement: Stable component names rather than import paths
Public configuration SHALL refer to component categories and stable registered type names and SHALL
NOT require Python `_target_` import paths.

#### Scenario: Moving a project implementation module
- **WHEN** a project keeps the same registry name while moving its Python module
- **THEN** existing experiment configuration remains semantically valid

### Requirement: Canonical resolved serialization
The config system SHALL produce deterministic YAML/plain-container output suitable for Run storage
and canonical scientific fingerprinting.

#### Scenario: Resolving equivalent mappings
- **WHEN** two equivalent configs differ only in mapping insertion order
- **THEN** canonical serialization and scientific fingerprints are identical
