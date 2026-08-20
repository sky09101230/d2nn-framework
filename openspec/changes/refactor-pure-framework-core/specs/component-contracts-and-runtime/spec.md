## ADDED Requirements

### Requirement: Generic component contracts
The framework SHALL define generic Sample, Batch, Field, Encoder, Propagation, Modulator,
OpticalOperator, Readout, OutputBundle, Objective, LossBundle, Metric, and TrainingRecipe contracts
without providing concrete scientific implementations.

#### Scenario: Implementing project-local components
- **WHEN** a project implements components conforming to the public contracts
- **THEN** those components can participate in framework composition without modifying Core

### Requirement: Ordered optical composition
OpticalSystem SHALL execute an ordered collection of arbitrary OpticalOperator instances from Field
to Field and SHALL NOT assume a fixed propagation/modulation pair.

#### Scenario: Mixing unrelated operator categories
- **WHEN** a project supplies propagation, modulation, lens, and custom operators in an order
- **THEN** OpticalSystem returns the result of executing exactly that order

### Requirement: Category-scoped explicit registry
Registry SHALL register project-owned factories under explicit categories, reject accidental
duplicates, preserve source metadata, and resolve component specs without Core defaults.

#### Scenario: Resolving a project component
- **WHEN** a project registers a local factory and resolves a matching ComponentSpec
- **THEN** the factory is constructed with validated parameters and its source remains inspectable

### Requirement: Multi-component training context
TrainingRecipe and RuntimeContext SHALL permit named collections of components, optimizers, and
schedulers and SHALL NOT prescribe supervised, single-stage, or single-optimizer updates.

#### Scenario: Alternating two optimizers
- **WHEN** a project recipe receives two named optimizers in its RuntimeContext
- **THEN** the contract permits the recipe to choose their update order without Engine assumptions

### Requirement: Neutral engine lifecycle and hooks
Engine SHALL manage ordered hook notifications, recipe execution, and Run success/failure lifecycle
without implementing scientific update logic.

#### Scenario: Recipe execution fails
- **WHEN** a project recipe raises an exception during Engine execution
- **THEN** failure hooks run, the Run is marked failed, and the exception remains visible
