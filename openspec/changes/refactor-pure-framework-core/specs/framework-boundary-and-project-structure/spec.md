## ADDED Requirements

### Requirement: Pure Framework Core boundary
Framework Core SHALL NOT contain a concrete dataset implementation, propagation algorithm,
modulation mechanism, task-specific readout, task-specific objective, task-specific metric,
optimizer algorithm, scheduler algorithm, or paper-specific training recipe.

#### Scenario: Inspecting Core implementations
- **WHEN** a maintainer audits files under `src/d2nn`
- **THEN** every implementation remains meaningful after replacing the dataset, optical algorithm,
  task, and paper

### Requirement: Four-layer ownership model
Documentation SHALL distinguish Framework, Research Project, future Components, and future Skill,
and SHALL assign scientific implementations to the Research Project or future Components layers.

#### Scenario: Locating a new propagation algorithm
- **WHEN** a researcher adds a project-specific propagation implementation
- **THEN** the documented ownership model places it outside Framework Core

### Requirement: Research project template
The repository SHALL provide a `project_template` with grouped configuration, experiment, local
component, script, test, and ignored run-output locations without shipping concrete science.

#### Scenario: Starting an unrelated research task
- **WHEN** a researcher copies the project template for a different dataset and optical model
- **THEN** the researcher can place every local component without editing Framework Core

### Requirement: Durable architecture documentation
The repository SHALL document architecture, framework boundaries, project structure, the Experiment
model, and Run format in dedicated files.

#### Scenario: Auditing the repository without reading source
- **WHEN** a researcher reads the required architecture documents
- **THEN** the Component, Experiment, Run, and layer boundaries are unambiguous
