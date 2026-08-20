## 1. Phase 1 Audit and Design

- [x] 1.1 Inspect the clean prototype branch and create `refactor/pure-framework-core` without discarding any existing work.
- [x] 1.2 Audit every tracked prototype file as KEEP, REDESIGN, MOVE, or DELETE with reason and target location.
- [x] 1.3 Create the pure-Core proposal, design, and capability specifications from the audit findings.
- [x] 1.4 Validate the change strictly, inspect the Phase 1 diff, and commit the audit/design baseline.

## 2. Phase 2 Pure Framework Core

- [ ] 2.1 Replace the old package namespaces with focused `contracts`, `runtime`, `experiment`, and `config` boundaries and pure-Core public exports.
- [ ] 2.2 Move and refine Sample, Batch, Field, OutputBundle, LossBundle, metric/artifact records, and training specification contracts.
- [ ] 2.3 Define generic Encoder, Propagation, Modulator, OpticalOperator, Readout, Objective, Metric, and TrainingRecipe contracts without concrete implementations.
- [ ] 2.4 Move ordered OpticalSystem composition into runtime and verify arbitrary operator order and optional trace with dummy operators.
- [ ] 2.5 Implement category-scoped Registry/RegistrySet and project-local factory resolution with no built-in scientific registrations.
- [ ] 2.6 Implement neutral RuntimeContext, Engine, and hooks that support named components/optimizers/schedulers and project-owned update order.
- [ ] 2.7 Implement config schema conversion, grouped composition, dot-list overrides, validation, and deterministic plain serialization.
- [ ] 2.8 Delete all audited concrete dataset, encoding, propagation, modulation, readout, objective, metric, optimizer builder, scheduler, and supervised-recipe code.
- [ ] 2.9 Inspect the Phase 2 diff and commit contract/runtime/config changes with a focused semantic commit.

## 3. Phase 3 Project Template and Documentation

- [ ] 3.1 Create the complete `project_template` directory contract with grouped configs, experiment, project-local component, script, test, and ignored runs locations.
- [ ] 3.2 Rewrite README around the D2NN research-organization framework and remove MNIST/package-benchmark positioning.
- [ ] 3.3 Add `docs/ARCHITECTURE.md`, `docs/FRAMEWORK_BOUNDARY.md`, `docs/PROJECT_STRUCTURE.md`, `docs/EXPERIMENT_MODEL.md`, and `docs/RUN_FORMAT.md`.
- [ ] 3.4 Verify the template contains no concrete scientific implementation, inspect the Phase 3 diff, and commit template/documentation changes.

## 4. Phase 4 Experiment and Run Services

- [ ] 4.1 Implement ComponentSpec, TrainingSpec, OptimizerSpec, SchedulerSpec, and ExperimentSpec with explicit scientific/execution boundaries.
- [ ] 4.2 Implement canonical scientific payload generation and deterministic experiment fingerprints that exclude machine-local execution values.
- [ ] 4.3 Implement unique Run identity, required directory layout, lifecycle manifest, summary, and execution provenance.
- [ ] 4.4 Implement append-only MetricCollection and open ArtifactStore with safe managed paths and arbitrary project-defined names/kinds.
- [ ] 4.5 Implement RunStore creation/loading/scanning plus malformed-entry reporting and structured RunQuery filters.
- [ ] 4.6 Implement config/provenance diff, metric-history alignment, artifact intersection, and serializable multi-Run CompareResult.
- [ ] 4.7 Inspect the Phase 4 diff and commit experiment/run/query/compare capabilities with a focused semantic commit.

## 5. Phase 5 Framework-Only Tests

- [ ] 5.1 Add reusable dummy project components and prove local registration/resolution without Framework Core edits.
- [ ] 5.2 Rewrite contract/runtime/config tests to cover composition, registry, validation, hooks, and multi-optimizer-compatible context.
- [ ] 5.3 Rewrite experiment tests for specification validation, scientific fingerprints, Run lifecycle, metrics, artifacts, provenance, store discovery, and query.
- [ ] 5.4 Add comparison tests for dotted config/provenance differences, metric alignment, and common artifact keys.
- [ ] 5.5 Add architecture boundary tests that reject concrete prototype modules/names and ensure tests do not download data, require CUDA, or import torchvision.
- [ ] 5.6 Remove prototype MNIST/ASM/phase-only/classification tests, inspect the Phase 5 diff, and commit the framework-only test suite.

## 6. Phase 6 Full Verification and Delivery

- [ ] 6.1 Run the complete pytest suite and resolve all failures without reintroducing concrete scientific implementations.
- [ ] 6.2 Run Ruff check/format, mypy, compileall, package import/build smoke, and `git diff --check`.
- [ ] 6.3 Run strict OpenSpec validation, reconcile specification drift, and record verified results and unresolved contracts.
- [ ] 6.4 Sync CodeGraph, inspect the new public call paths, and verify the final worktree contains only intended changes.
- [ ] 6.5 Create any final focused validation/handoff commit and push `refactor/pure-framework-core` to current origin without force or merge.
