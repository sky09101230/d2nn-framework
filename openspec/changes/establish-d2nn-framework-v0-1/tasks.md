## 1. Package Foundation

- [x] 1.1 Create the `src/d2nn` package layout, public API boundaries, `pyproject.toml`, and minimal runtime/development dependency groups.
- [x] 1.2 Add pytest configuration and import/install smoke tests that run from a clean environment without relying on the repository root being on `PYTHONPATH`.
- [x] 1.3 Add concise README architecture and scope documentation that identifies Framework, Research Project, and future Skill as separate layers.

## 2. Field and Optical Core

- [x] 2.1 Implement the `Field` dataclass with rank/dtype/metadata validation and focused failure-path tests.
- [x] 2.2 Implement Field amplitude, phase, intensity, power, and `to(...)` behavior with numerical and autograd tests.
- [x] 2.3 Implement the `OpticalOperator` base contract and compatibility validation helpers.
- [x] 2.4 Implement differentiable angular-spectrum propagation that reads wavelength/spacing from Field, with reference-value, shape, metadata, and gradient tests.
- [x] 2.5 Implement trainable/fixed phase-only modulation with identity, unit-magnitude, serialization, and gradient tests.
- [x] 2.6 Implement ordered `OpticalSystem` composition and opt-in trace, including tests that prove execution order and no default intermediate collection.

## 3. Task Pipeline and Training Contracts

- [x] 3.1 Implement `Sample`, `OutputBundle`, and `LossBundle` containers with validation and stable public fields.
- [x] 3.2 Implement the Encoder contract and built-in amplitude encoder with explicit `amplitude` and `sqrt_intensity` mappings.
- [x] 3.3 Implement `TaskModel` composition and a ten-region detector Readout with batch/shape tests.
- [x] 3.4 Implement Objective and Metric contracts plus minimal supervised classification objective and accuracy metric.
- [x] 3.5 Implement TrainingRecipe and Trainer boundaries plus a single-stage supervised recipe that returns structured losses and metrics.
- [x] 3.6 Add integration tests that swap Encoder, propagation, Readout, and Objective independently without defining a new OpticalSystem class.

## 4. Configuration and Extension

- [x] 4.1 Implement category-scoped registries with built-in registrations, duplicate detection, and project-local registration metadata.
- [x] 4.2 Define concept-oriented YAML schemas and Hydra/OmegaConf composition without exposing `_target_` as the public component contract.
- [x] 4.3 Implement recursive component construction and fail-fast validation for unknown types, invalid parameters, and incompatible compositions.
- [x] 4.4 Implement canonical resolved-config serialization and hashing, with determinism tests covering defaults and command-line overrides.
- [x] 4.5 Add a test project component that registers and resolves through the same mechanism as built-ins without editing Framework core.

## 5. Run and Provenance Management

- [x] 5.1 Implement unique Run creation, managed directory layout, immutable resolved-config snapshot, and non-overwrite tests.
- [x] 5.2 Implement manifest collection for framework/config identity, command, lifecycle status, Git state, dependency versions, device, and operating system.
- [x] 5.3 Implement append-only JSONL metrics, summary writing, and explicit completed/failed/incomplete state transitions with interrupted-run tests.
- [x] 5.4 Implement checkpoint save/load metadata, matching-hash resume validation, and parent-checkpoint tracking for derived Runs.
- [x] 5.5 Implement artifact registration for figures, fields, phase masks, and predictions so every artifact can be traced to its Run and step.

## 6. MNIST Vertical Slice

- [x] 6.1 Add the complete MNIST reference configuration using scalar single-wavelength Field, alternating ASM/phase-only operators, ten-region readout, supervised objective, metrics, recipe, and Run outputs.
- [x] 6.2 Add an offline in-memory CPU smoke test covering forward, finite loss, backward, one optimizer update, and required gradients.
- [x] 6.3 Add checkpoint round-trip and completed-Run artifact tests that cross-check run ID and config hash across manifest, summary, metrics, and checkpoint.
- [x] 6.4 Add an optional real-MNIST example command and documentation that clearly labels its results as an integration example rather than a benchmark claim.

## 7. Contract and Release Verification

- [x] 7.1 Run focused contract tests after each layer and finish with the complete offline pytest suite and package build/install smoke test.
- [x] 7.2 Run formatting, lint/type checks, `git diff --check`, and verify no test depends on network, CUDA, or an existing local dataset.
- [x] 7.3 Validate all OpenSpec artifacts in strict non-interactive mode and reconcile any implementation/API drift back into this change before completion.
- [x] 7.4 Refresh the existing CodeGraph index after source creation and inspect the public `Sample -> Field -> OpticalSystem -> OutputBundle -> LossBundle` call path.
- [x] 7.5 Record verified commands, results, known limitations, and the remaining real-project validation gate in the implementation handoff.
