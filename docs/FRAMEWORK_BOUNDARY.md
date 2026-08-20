# Framework Boundary

## Razor

For every Core class or module, ask:

> If the dataset, optical algorithm, task, and paper are all replaced, does this responsibility
> still exist?

Only responsibilities that survive that replacement belong to Framework Core.

## Normative exclusion

Core SHALL NOT contain concrete:

- dataset implementation;
- propagation algorithm;
- modulation mechanism;
- task-specific readout;
- task-specific objective;
- task-specific metric;
- optimizer algorithm;
- scheduler algorithm;
- paper-specific training recipe.

Core may fully implement generic mechanisms such as Registry resolution, ordered operator
composition, config validation, Run lifecycle, artifact indexing, metric alignment, and config diff.
Core standardizes metric records and persistence, but not whether a metric computes per sample,
batch, epoch, dataset, or external evaluation.

## Four layers

### Framework

Defines where code belongs, component responsibilities, Experiment/Run schemas, identity,
provenance, storage, discovery, query, and comparison. It is implemented here.

### Research Project

Owns concrete data providers, encoders, optical algorithms, models, readouts, objectives, metrics,
optimizer/scheduler choices, training recipes, experiments, and scripts. It uses the
`project_template` layout and explicitly registers local components. Scientific phase, field,
curve, and Run-comparison visualization also belongs here.

### Future Components

May package reusable scientific implementations shared by projects. Reuse does not make an
algorithm part of Core; this layer remains optional and is not implemented in this change.

### Future Skill

May initialize projects, audit old repositories, migrate layouts, validate contracts, and compare
Runs. It consumes stable Framework conventions and serialized records but is not a runtime
dependency and is not implemented in this change.

## Promotion rule

Repeated use across projects is not sufficient for promotion into Core. A capability is a Core
candidate only when its semantics are independent of the concrete scientific method and task.
