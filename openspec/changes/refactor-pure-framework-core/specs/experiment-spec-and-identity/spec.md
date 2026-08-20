## ADDED Requirements

### Requirement: Experiment-centered specification
ExperimentSpec SHALL express metadata, data provider, encoder, optical system, readout, objective,
metrics, training recipe, optimizer specs, scheduler specs, duration or stopping policy, evaluation
policy, artifact policy, and execution configuration as serializable structure.

#### Scenario: Describing an experiment before construction
- **WHEN** a project creates an ExperimentSpec using registered component references
- **THEN** the full scientific experiment can be inspected without instantiating its components

### Requirement: Component Experiment Run separation
The framework SHALL treat Component as scientific implementation, Experiment as a scientific
configuration of components and policies, and Run as one actual execution of an Experiment.

#### Scenario: Repeating one experiment
- **WHEN** the same Experiment executes with different seeds or machines
- **THEN** the executions have different run IDs and the same experiment fingerprint

### Requirement: Scientific identity boundary
The experiment fingerprint SHALL be derived deterministically from canonical scientific
configuration and SHALL exclude execution-only values including data roots, run roots, worker counts,
device selection, launcher details, and machine-local paths.

#### Scenario: Moving data and run directories
- **WHEN** two ExperimentSpecs differ only in execution paths and worker counts
- **THEN** their experiment fingerprints are identical

### Requirement: Meaningful scientific changes affect identity
The framework SHALL produce a different experiment fingerprint when component types or parameters,
training protocol/specs, evaluation policy, or artifact policy change.

#### Scenario: Replacing a propagation component
- **WHEN** a project changes the registered propagation type in otherwise identical scientific config
- **THEN** the experiment fingerprint changes

### Requirement: Run identity is execution identity
Each Run SHALL have a unique run ID independent of the experiment fingerprint and SHALL retain the
fingerprint in its manifest.

#### Scenario: Two immediate executions
- **WHEN** two Runs are created for the same ExperimentSpec under one store
- **THEN** they receive distinct run IDs and both manifests reference the same fingerprint
