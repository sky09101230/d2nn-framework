## ADDED Requirements

### Requirement: Project-local visualization package
The research project template SHALL include `src/project/visualization/` for project-specific phase,
field, curve, and comparison plotting code.

#### Scenario: Adding a phase-mask plot
- **WHEN** a researcher implements a plot whose meaning depends on a project field or phase convention
- **THEN** the documented template places it under the project's visualization package

### Requirement: Framework comparison remains visualization-neutral
Framework Core SHALL provide structured comparison data and SHALL NOT provide scientific plotting,
winner selection, or domain-specific curve interpretation.

#### Scenario: Rendering shared metric histories
- **WHEN** project visualization consumes `CompareResult.shared_metrics`
- **THEN** plot styling and scientific interpretation occur outside Framework Core
