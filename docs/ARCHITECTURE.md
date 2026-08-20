# Architecture

## Product layers

```text
Future Skill ── automates init, audit, migration, validation, comparison
     │
Research Project ── owns data, algorithms, tasks, recipes, experiment configs
     │
Future Components ── optional reusable scientific implementations
     │
Framework ── owns contracts, organization, identity, records, discovery, comparison
```

Framework is the only layer implemented in this repository. A research project depends on it; the
framework never imports the project.

## Package responsibilities

| Package | Responsibility |
|---|---|
| `d2nn.contracts` | Task-neutral values and interfaces at project/framework boundaries |
| `d2nn.runtime` | Explicit component registration, ordered composition, hooks, and lifecycle shell |
| `d2nn.experiment` | Experiment definition/identity and Run persistence/discovery/comparison |
| `d2nn.config` | Project-owned config composition, validation, plain serialization, resolution |

Dependencies point inward toward contracts. Experiment storage can use config serialization;
runtime may use contracts and a Run lifecycle; contracts do not know runtime or storage.

## Generic execution shape

Projects may use the convenience optical task composition:

```text
Sample -> project Encoder -> Field
      -> OpticalSystem(project OpticalOperator...)
      -> project Readout -> OutputBundle
```

This is not a mandatory training architecture. A project TrainingRecipe receives a `RuntimeContext`
with named components, optimizers, schedulers, Run, and state. It owns stages, backward calls,
freezing, alternating updates, and evaluation. `Engine` only wraps lifecycle and hooks.

`ExperimentSpec` does not encode that convenience topology. It stores arbitrary named component
references, so a project may describe multiple systems and objectives or peer components such as a
Generator and Scorer without changing Core.

## Stable data plane

An `ExperimentSpec` describes science before object construction and separates `scientific`,
`execution`, and `recording` configuration. A Registry resolves named component references and
captures their actual module/class identity. `experiment_fingerprint` hashes only the scientific
domain. `RunStore` creates a unique Run for one execution, persists component-resolution provenance,
and appends open metric and artifact records. RunStore/RunQuery/Compare then operate on serialized
records without importing the original project implementations.
