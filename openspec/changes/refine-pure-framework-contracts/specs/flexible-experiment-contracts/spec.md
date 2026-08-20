## ADDED Requirements

### Requirement: Arbitrary named experiment components
`ExperimentSpec` SHALL describe project components as a mapping of stable instance names to
`ComponentSpec` values and SHALL NOT require singular encoder, optical-system, readout, objective, or
metric slots.

#### Scenario: Describing Generator and Scorer components
- **WHEN** a project defines named `generator`, `scorer`, `system_a`, `system_b`, and multiple
  objective components
- **THEN** `ExperimentSpec` serializes every component without assigning a Framework-owned topology

### Requirement: Convenience task composition remains optional
`TaskModel` SHALL remain an optional convenience composition for an encoder, one optical system, and
a readout without constraining `ExperimentSpec`.

#### Scenario: Using a simple feed-forward task
- **WHEN** a project uses the ordinary encoder-system-readout flow
- **THEN** it can use `TaskModel` while its experiment still uses named components

### Requirement: Three configuration domains
Experiment serialization SHALL contain distinct `scientific`, `execution`, and `recording` mappings.
Scientific content SHALL include named component references and research protocol; execution SHALL
include machine or launch values such as seed, device, workers, and data paths; recording SHALL
include metric, log, checkpoint, artifact, and visualization persistence policy.

#### Scenario: Changing a checkpoint retention policy
- **WHEN** two experiment configurations differ only in `recording`
- **THEN** the difference is represented outside both scientific protocol and execution environment

### Requirement: Scientific-only experiment fingerprint
The experiment fingerprint SHALL be the deterministic canonical hash of the complete `scientific`
mapping and SHALL exclude metadata, execution, and recording.

#### Scenario: Repeating science with different execution and recording
- **WHEN** two experiments have identical scientific mappings but different seed, device, data path,
  worker count, logging, checkpoint, artifact, or visualization policy
- **THEN** their experiment fingerprints are identical

#### Scenario: Changing one named component
- **WHEN** the registered type or parameters of a named component change
- **THEN** the experiment fingerprint changes
