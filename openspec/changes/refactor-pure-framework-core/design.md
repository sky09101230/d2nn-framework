## Context

The current repository is a first prototype built around one complete MNIST D2NN execution path.
Its useful generic ideas—Field semantics, operator composition, registries, and Run provenance—are
mixed with concrete ASM, phase-only, classification, Accuracy, Adam/SGD, and supervised-training
decisions. The detailed file disposition is recorded in `audit.md`.

The new stakeholder is a research project that changes algorithms and tasks repeatedly but needs a
stable code layout, experiment identity, run format, and comparison surface. A future Skill will use
the same rules to initialize, audit, migrate, and compare projects, so filesystem and serialized
contracts are at least as important as Python convenience APIs.

## Goals / Non-Goals

**Goals:**

- Make Framework Core independent of any concrete dataset, optical algorithm, task, paper, metric,
  optimizer algorithm, scheduler algorithm, or training recipe.
- Give project-local components stable contracts and registration/configuration mechanisms without
  requiring edits to `src/d2nn`.
- Make Experiment the central scientific definition and Run one execution of that definition.
- Separate scientific identity from machine-local execution configuration.
- Persist open metric and artifact records, discover Runs, query them, and compare aligned data.
- Provide a project template and durable documentation that a future Skill can inspect.

**Non-Goals:**

- Backward compatibility with the unpublished prototype API or its concrete MNIST example.
- Any built-in propagation, modulation, dataset, readout, objective, metric, optimizer, scheduler,
  recipe, plotting function, CLI, WebUI, cloud store, distributed runtime, or benchmark.
- Solving every GAN/VAE/staged-training execution pattern in v0.1; the contract only keeps those
  patterns possible.
- Publishing to PyPI or creating the future project-management Skill.

## Decisions

### 1. Enforce a four-layer product boundary

`Framework` owns contracts and generic mechanisms. A `Research Project` owns scientific
implementations and experiment definitions. A future `Components` package may publish reusable
research algorithms without moving them into Core. A future `Skill` automates the conventions but
does not become a runtime dependency.

Every Core symbol is tested by the replacement question: if dataset, optical algorithm, task, and
paper all change, the symbol must still make sense. Keeping the prototype algorithms under a
`reference` namespace was rejected because it would keep product ownership ambiguous.

### 2. Reorganize around contracts, runtime, experiment, and config

The package becomes:

```text
d2nn/contracts/   semantic containers and component/training interfaces
d2nn/runtime/     composition, registry, engine context, and hooks
d2nn/experiment/  spec, identity, run, records, store, query, compare
d2nn/config/      schema conversion, composition, resolution, validation
```

The old implementation-family namespaces are removed. `Field` remains a dataclass around a complex
PyTorch Tensor; trainable components may remain `nn.Module` contracts because PyTorch is a deliberate
numerical/runtime dependency, not a scientific algorithm choice.

### 3. Represent component use as data before constructing objects

`ComponentSpec(category, type, params, name)` identifies a project-owned implementation by a stable
registry name. `Registry` stores category-scoped factories and their source metadata; Core ships no
default scientific registrations. Resolution is explicit and fails on unknown categories/types,
duplicate names, or invalid constructor arguments.

Direct public `_target_` import paths were rejected because they couple durable experiment records
to Python module layouts. Automatic plugin discovery was deferred because explicit project startup
registration is easier to audit.

### 4. Make ExperimentSpec explicit and split identity domains

`ExperimentSpec` contains metadata plus scientific sections for data provider, encoder, ordered
optical operators, readout, objective, metrics, training recipe, optimizer/scheduler specs, duration
or stopping policy, evaluation policy, and artifact policy. `execution` separately contains seed,
device, workers, local roots, launcher, and other machine/runtime values.

`experiment_fingerprint` is the SHA-256 hash of a canonical JSON representation of the scientific
payload only. Metadata labels and execution values do not change it. `run_id` is a unique timestamp
identifier with a fingerprint prefix and collision suffix. This permits repeated seeds, machines,
and storage roots to remain Runs of one scientific Experiment.

Hashing the full resolved config was rejected because it treats paths and worker counts as
scientific changes. Allowing arbitrary exclusion lists was rejected for v0.1 because identity would
become project-dependent and hard to compare.

### 5. Use open, append-only records

Each metric observation is one `MetricRecord(name, value, step, epoch, split, metadata, timestamp)`.
Each artifact is one `ArtifactRecord(name, kind, path, step, split, producer, metadata, timestamp)`.
Names and kinds are validated as non-empty strings but never enumerated by Core. Metric and artifact
stores use JSONL indexes so partial runs remain readable and appends do not rewrite history.

The Run layout is fixed at the container level:

```text
run/
  experiment.yaml
  resolved_config.yaml
  manifest.json
  metrics/records.jsonl
  checkpoints/
  artifacts/records.jsonl
  provenance/
```

Core manages paths and metadata but does not decide checkpoint serialization or scientific artifact
formats. The prototype's Torch model/single-optimizer checkpoint API is therefore removed.

### 6. Keep Run, storage, discovery, query, and comparison separate

`Run` manages one lifecycle and delegates record persistence. `RunStore` owns a runs root, creates or
loads Runs, and scans valid manifests while reporting malformed entries rather than crashing the
entire scan. `RunQuery` carries fingerprint, tags, statuses, and dotted config predicates.

`compare_runs` returns a `CompareResult` containing metadata/provenance differences, flattened config
differences, common metric names with histories aligned by step/epoch/split, and common artifact
name/kind keys. It does not select winners or plot domain-specific figures.

Using a database was rejected for v0.1 because filesystem records are inspectable, portable, and
sufficient for project-local scale.

### 7. Make configuration composable but project-owned

Core provides schema conversion/validation and an OmegaConf-based composer that reads an experiment
file with grouped defaults from a project config root, applies later fragments in order, and then
applies dot-list overrides. Group names follow research concepts, but Core provides no `mnist.yaml`,
`asm.yaml`, or other concrete option.

One giant config remains accepted as an already-composed input to validation, but the template shows
grouped directories. Hydra runtime integration was rejected for this slice; the small composition
contract supplies the needed deterministic behavior without adding launcher semantics.

### 8. Replace single-step Trainer with a neutral lifecycle

`RuntimeContext` exposes named components, optimizers, schedulers, the active Run, and arbitrary
state mappings. `TrainingRecipe.execute(context)` owns all stages and update ordering. `Engine`
surrounds recipe execution with ordered hooks and Run lifecycle transitions but never performs a
backward pass or optimizer step itself.

This design permits zero, one, or multiple optimizers and alternating/staged recipes. Core only
defines `OptimizerSpec` and `SchedulerSpec`; actual algorithms are resolved from project registries.

### 9. Treat the project template as a machine-readable contract

`project_template/` contains grouped config directories, experiment definitions, all project-local
component categories, scripts, tests, and an ignored runs directory. A concise template README states
which files are user-owned and how they connect to Framework contracts. Placeholder directories are
kept with `.gitkeep`; no dummy scientific implementation is shipped in the template.

## Risks / Trade-offs

- [Breaking the prototype may inconvenience early users] → Preserve the prototype commit and its
  completed OpenSpec change; document the replacement rather than deleting history.
- [Generic mappings can become weakly typed] → Use focused dataclasses at public/serialized
  boundaries and validate required fields, JSON compatibility, finite metric values, and safe paths.
- [Scientific/execution identity classification can be debated] → Fix a conservative v0.1 boundary,
  document it, and expose the canonical scientific payload for review.
- [JSONL appends are not a multi-process transaction system] → Guarantee process-local atomic
  append behavior only and document concurrent writers as unresolved.
- [A neutral Engine does less work for simple projects] → Keep it small; projects can write direct
  orchestration while still using ExperimentSpec and RunStore.
- [Moving modules breaks imports] → Rewrite the complete internal test suite and public exports in
  the same branch; no compatibility shims will re-expose concrete implementations.

## Migration Plan

1. Commit this audit, proposal, design, specs, and task plan as the Phase 1 decision record.
2. Replace package boundaries and remove all audited concrete implementation files.
3. Add the project template and boundary/architecture documentation.
4. Implement experiment identity, Run records, stores, queries, and comparison.
5. Replace tests with dummy project-local components and validate extension without Core edits.
6. Run pytest, Ruff check/format, mypy, compileall, strict OpenSpec validation, diff checks, and
   CodeGraph sync before semantic commits and branch push.

Rollback is a branch deletion or checkout of prototype commit `3037b45`; no remote default branch or
stored Run is migrated in place.

## Open Questions

- Whether future concurrent/multi-process metric writers require locking or a database backend.
- Whether a later capability should define typed checkpoint records in addition to open artifacts.
- Whether evaluation deserves its own executable recipe contract or remains a policy plus project
  runtime concern.
- Which fields future real projects need in scientific identity beyond the fixed v0.1 schema.
