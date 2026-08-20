## Context

`ExperimentSpec` currently exposes fixed `data`, `encoder`, `optical_system`, `readout`,
`objective`, and `metrics` slots. That shape is convenient for one feed-forward task but is not a
general experiment description: a Generator/Scorer experiment or two-system comparison must invent
meanings for those slots. The current scientific payload also includes artifact policy, while Run
comparison collapses all resolved configuration into one difference list.

Registry entries preserve a caller-supplied source label, but the Run format does not preserve which
module and class a stable registry name resolved to. `Metric` prescribes a sample-level call shape,
and `Field.power()` returns only an unweighted pixel sum. Both contracts can mislead future projects.

This is a Framework contract refinement. Concrete datasets, propagation, optimization, metrics,
training recipes, and visualizations remain project-owned.

## Goals / Non-Goals

**Goals:**

- Describe arbitrary named component graphs without embedding a task topology in `ExperimentSpec`.
- Make scientific identity independent of machine settings and recording policy.
- Keep comparison output structured by configuration domain and semantically neutral.
- Persist auditable component resolution metadata for each Run.
- Preserve open metric persistence and give Field intensity aggregation unambiguous names.
- Give project-local scientific visualization an explicit template location.

**Non-Goals:**

- Build a dependency graph executor or infer connections between named components.
- Replace `TaskModel`, `TrainingSpec`, registry construction, or the neutral Engine.
- Define physical power normalization, dataset-level metric lifecycles, or plotting APIs.
- Add compatibility shims for the prototype serialized format.

## Decisions

### 1. `ExperimentSpec` uses named components plus three serialized domains

`ExperimentSpec.components` becomes a mapping from project-chosen instance names to
`ComponentSpec`. The existing `TrainingSpec` and evaluation policy stay typed scientific content,
and a free `scientific` mapping carries additional project-owned protocol values. Serialization is:

```yaml
metadata: {...}
scientific:
  components: {...}
  training: {...}
  evaluation_policy: {...}
  parameters: {...}
execution: {...}
recording: {...}
```

The fingerprint hashes only the complete serialized `scientific` mapping. `recording` owns metric,
log, checkpoint, artifact, and visualization retention/output policy. An arbitrary named mapping was
chosen over role-specific lists because names provide stable config paths without defining a graph.
Adding a new graph abstraction was rejected as outside this refinement.

### 2. Comparison mirrors the three-domain boundary

`CompareResult` exposes `scientific_differences`, `execution_differences`,
`recording_differences`, `provenance_differences`, `shared_metrics`, and `shared_artifacts`.
Each config difference list is produced from only its corresponding top-level mapping. Metadata
remains descriptive and outside all identity/difference domains.

### 3. Metric implementation lifecycle is project-owned

`Metric` remains an optional marker extension point but declares no abstract `compute` method.
Framework Core standardizes only finite scalar `MetricRecord` values and append-only
`MetricCollection` persistence. A project may compute records per sample, batch, epoch, dataset, or
external evaluation without changing Core.

### 4. Registry captures actual resolution records; Run persists a manifest

After `Registry.create` succeeds, it records the config path, registry category/name, registration
source, and the constructed object's concrete module, class name, and qualified class name.
`RegistrySet.resolution_manifest()` returns a deterministic JSON-compatible mapping. `RunStore`
accepts that manifest at creation and always writes `provenance/components.json`; an empty mapping
means no project component had been resolved at the capture point. This keeps experiment persistence
decoupled from registry construction while making the handoff explicit.

Factory identity alone was rejected because a factory function can return a class from another
module. Import-path configuration was rejected because stable registry names remain the public
configuration contract.

### 5. Field exposes intensity aggregates, not claimed watts

`intensity_sum()` returns the previous unweighted sample sum. `area_integrated_intensity()` multiplies
that sum by `dy * dx`. Neither method is named `power`: physical watts additionally depend on the
project's field normalization and medium conventions. The old `power()` method is removed so new
efficiency code cannot silently reuse ambiguous semantics.

### 6. Scientific plotting stays project-local

The template adds `src/project/visualization/`. Core comparison remains normalized data only; phase,
field, curve, and cross-run plotting modules belong in that project package.

## Risks / Trade-offs

- [Breaking serialized format] Existing prototype configs cannot be loaded unchanged → Document the
  new three-domain schema and update every repository fixture atomically.
- [Resolution capture timing] A Run created before resolution has an empty component manifest → Make
  the explicit `RegistrySet.resolution_manifest()` handoff prominent and test actual populated
  provenance.
- [Named components do not describe wiring] Projects still own graph construction → Keep this
  deliberate; a general graph contract needs separate evidence and design.
- [Area-integrated intensity is not automatically physical watts] Users may still over-interpret the
  value → Use an explicit name and documentation that normalization remains project-owned.

## Migration Plan

1. Update OpenSpec requirements and dummy fixtures to establish the new contract.
2. Change serialization/validation and comparison field names together.
3. Add resolution tracking and Run provenance persistence, then update Run-format documentation.
4. Rename Field aggregation methods and add the template visualization package.
5. Run tests, lint, type checks, compilation, and strict OpenSpec validation before committing.

Rollback is a normal branch revert; no existing Run data is rewritten in place.

## Open Questions

None for this refinement. A future change may define a graph composition schema or non-scalar metric
record type if real projects demonstrate that need.
