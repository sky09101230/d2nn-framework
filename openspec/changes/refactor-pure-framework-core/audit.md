# Phase 1 Repository Audit

## Decision rule

A file belongs to Framework Core only when its responsibility remains valid after the dataset,
optical algorithm, task, and paper are all replaced. `MOVE` preserves a valid responsibility at a
clearer boundary; `DELETE` removes prototype-specific implementation, not Git history.

## Audit

| File | Current responsibility | Decision | Reason | Target |
|---|---|---|---|---|
| `.codegraph/.gitignore` | Keeps the local CodeGraph database untracked | KEEP | Repository tooling, not research behavior | unchanged |
| `.codex/skills/openspec-apply-change/SKILL.md` | OpenSpec apply workflow | KEEP | Project development tooling | unchanged |
| `.codex/skills/openspec-archive-change/SKILL.md` | OpenSpec archive workflow | KEEP | Project development tooling | unchanged |
| `.codex/skills/openspec-explore/SKILL.md` | OpenSpec exploration workflow | KEEP | Project development tooling | unchanged |
| `.codex/skills/openspec-propose/SKILL.md` | OpenSpec proposal workflow | KEEP | Project development tooling | unchanged |
| `.codex/skills/openspec-sync-specs/SKILL.md` | OpenSpec spec-sync workflow | KEEP | Project development tooling | unchanged |
| `.gitignore` | Ignores Python/build/run state | REDESIGN | Must also preserve empty template directories without tracking runtime outputs | `.gitignore` plus template `.gitkeep` files |
| `README.md` | Presents a runnable MNIST/ASM package | REDESIGN | Product identity must become a research-organization framework | `README.md` |
| `configs/mnist.yaml` | Concrete MNIST/ASM/phase/classification experiment | DELETE | Concrete dataset, algorithms, metric, optimizer, and recipe are forbidden in Core | Project history only; no Core replacement |
| `examples/train_mnist.py` | Concrete supervised MNIST runner | DELETE | Task- and algorithm-specific executable | Future research project or components package |
| `openspec/changes/establish-d2nn-framework-v0-1/.openspec.yaml` | Prototype change metadata | KEEP | Preserves the complete prototype decision history | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/proposal.md` | Prototype scope and rationale | KEEP | Historical evidence must not be lost | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/design.md` | Prototype architecture decisions | KEEP | Historical evidence, even where superseded | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/tasks.md` | Completed prototype task ledger | KEEP | Verifiable implementation history | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/implementation_log.md` | Prototype verification handoff | KEEP | Preserves verified baseline and limitations | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/specs/component-configuration/spec.md` | Prototype registry/config requirements | KEEP | Historical delta; new change supersedes its concrete defaults | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/specs/experiment-run-provenance/spec.md` | Prototype Run requirements | KEEP | Historical delta; new change replaces identity/artifact semantics | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/specs/field-contract/spec.md` | Field contract requirements | KEEP | Historical basis for the retained Field concept | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/specs/mnist-reference-experiment/spec.md` | MNIST vertical-slice requirement | KEEP | Historical only; no longer a Core capability | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/specs/optical-system-composition/spec.md` | Operator composition requirements | KEEP | Historical basis for generic composition | unchanged |
| `openspec/changes/establish-d2nn-framework-v0-1/specs/task-pipeline-contracts/spec.md` | Prototype task/training contracts | KEEP | Historical basis, explicitly superseded where narrow | unchanged |
| `openspec/config.yaml` | OpenSpec workflow config | REDESIGN | Add the pure-Core product boundary as planning context | `openspec/config.yaml` |
| `pyproject.toml` | Package metadata and dependencies, including MNIST extra | REDESIGN | Remove dataset extra and describe the framework-only product | `pyproject.toml` |
| `src/d2nn/__init__.py` | Public prototype exports | REDESIGN | Export stable framework contracts and services only | `src/d2nn/__init__.py` |
| `src/d2nn/contracts.py` | Sample, output, loss, step-result containers | MOVE | Valid concepts need separate focused contracts; step result is too supervised | `src/d2nn/contracts/{sample,output,objective,metric,training}.py` |
| `src/d2nn/data/__init__.py` | Exports MNIST provider | DELETE | Core has no dataset implementations | No Core replacement; data-provider role lives in `ExperimentSpec` |
| `src/d2nn/data/mnist.py` | Torchvision MNIST loader | DELETE | Concrete dataset implementation | Research project local component |
| `src/d2nn/encoders/__init__.py` | Exports encoder contract and amplitude implementation | MOVE | Contract remains, concrete implementation does not | `src/d2nn/contracts/component.py` |
| `src/d2nn/encoders/base.py` | `Encoder: Sample -> Field` contract | MOVE | Generic component contract | `src/d2nn/contracts/component.py` |
| `src/d2nn/encoders/amplitude.py` | Amplitude/sqrt-intensity encoding | DELETE | Concrete optical encoding algorithm | Research project local component |
| `src/d2nn/experiment/__init__.py` | Exports prototype Run | REDESIGN | Experiment becomes the primary public model | `src/d2nn/experiment/__init__.py` |
| `src/d2nn/experiment/run.py` | Run lifecycle, fixed artifacts, full-config hash, single optimizer checkpoint | REDESIGN | Valid provenance base, but identity/artifact/checkpoint assumptions violate new boundary | Split across `experiment/{run,artifact,identity}.py` |
| `src/d2nn/fields/__init__.py` | Exports Field | MOVE | Field is a core contract rather than a standalone implementation family | `src/d2nn/contracts/field.py` |
| `src/d2nn/fields/field.py` | Complex tensor semantic container | MOVE | Generic, retained with focused contract semantics | `src/d2nn/contracts/field.py` |
| `src/d2nn/metrics/__init__.py` | Exports metric contract and Accuracy | MOVE | Preserve contract, remove concrete metric | `src/d2nn/contracts/metric.py` |
| `src/d2nn/metrics/base.py` | Metric callable contract | MOVE | Generic but needs record/collection semantics | `src/d2nn/contracts/metric.py` |
| `src/d2nn/metrics/classification.py` | Accuracy metric | DELETE | Task-specific metric | Research project local component |
| `src/d2nn/models.py` | Fixed Encoder-System-Readout `TaskModel` | MOVE | Composition mechanism is useful but should not define an Experiment | `src/d2nn/runtime/task_model.py` |
| `src/d2nn/objectives/__init__.py` | Exports objective contract and classification objective | MOVE | Preserve contract, remove concrete objective | `src/d2nn/contracts/objective.py` |
| `src/d2nn/objectives/base.py` | Objective callable contract | MOVE | Generic objective boundary | `src/d2nn/contracts/objective.py` |
| `src/d2nn/objectives/classification.py` | Cross-entropy/power objective | DELETE | Task-specific loss implementation | Research project local component |
| `src/d2nn/optics/__init__.py` | Exports optical contracts, system, ASM, phase-only | MOVE | Keep contracts/composition, remove algorithms | `contracts/component.py`, `runtime/optical_system.py` |
| `src/d2nn/optics/base.py` | `OpticalOperator: Field -> Field` | MOVE | Generic component contract | `src/d2nn/contracts/component.py` |
| `src/d2nn/optics/modulation.py` | Phase-only modulator | DELETE | Concrete modulation mechanism | Research project local component |
| `src/d2nn/optics/propagation.py` | Angular-spectrum propagation | DELETE | Concrete propagation algorithm | Research project local component |
| `src/d2nn/optics/system.py` | Ordered operator composition and trace | MOVE | Generic execution mechanism | `src/d2nn/runtime/optical_system.py` |
| `src/d2nn/py.typed` | Typing marker | KEEP | Package contract metadata | unchanged |
| `src/d2nn/readouts/__init__.py` | Exports readout contract and detector | MOVE | Keep contract, remove task implementation | `src/d2nn/contracts/component.py` |
| `src/d2nn/readouts/base.py` | `Readout: Field -> OutputBundle` | MOVE | Generic component contract | `src/d2nn/contracts/component.py` |
| `src/d2nn/readouts/regions.py` | Ten-region classification detector | DELETE | Task-specific readout | Research project local component |
| `src/d2nn/training/__init__.py` | Exports recipe, supervised recipe, trainer | MOVE | Keep generic lifecycle contracts only | `contracts/training.py`, `runtime/engine.py` |
| `src/d2nn/training/base.py` | Single-model/single-optimizer step API | REDESIGN | Blocks staged, alternating, and multi-optimizer research | `src/d2nn/contracts/training.py` |
| `src/d2nn/training/supervised.py` | Supervised training algorithm | DELETE | Concrete training recipe | Research project local component |
| `src/d2nn/training/trainer.py` | Thin single-recipe trainer | REDESIGN | Replace with neutral engine/context/hooks lifecycle | `src/d2nn/runtime/{engine,hooks}.py` |
| `src/d2nn/visualization/__init__.py` | Empty visualization namespace | DELETE | No current Core responsibility; structured records already enable future visualization | Future separate visualization layer |
| `tests/test_config.py` | Tests hard-coded MNIST registry/building | REDESIGN | Replace with project-local dummy registrations and composed schema tests | `tests/test_config.py`, `tests/dummies.py` |
| `tests/test_field.py` | Field validation and derived quantities | REDESIGN | Retain intent against moved contract API | `tests/test_contracts.py` |
| `tests/test_import.py` | Public package smoke | REDESIGN | Assert only pure-Core exports and absence of concrete algorithms | `tests/test_import.py` |
| `tests/test_optics.py` | ASM, phase-only, and composition tests | REDESIGN | Delete algorithm assertions; retain composition through dummy operators | `tests/test_runtime.py` |
| `tests/test_pipeline.py` | Prototype concrete pipeline and swap tests | REDESIGN | Use dummy components to test extension without Core edits | `tests/test_runtime.py`, `tests/test_registry.py` |
| `tests/test_reference.py` | MNIST vertical-slice training integration | DELETE | Tests a concrete task, optimizer, loss, and algorithms | Replaced by dummy framework integration tests |
| `tests/test_run.py` | Prototype lifecycle, fixed artifact kinds, config-hash checkpoint | REDESIGN | Preserve lifecycle intent with open artifacts, split identities, stores, and compare | `tests/test_experiment.py`, `tests/test_compare.py` |

## Findings

1. The current implementation is structurally a runnable MNIST D2NN package because the default
   builder owns concrete components and optimizer algorithms.
2. Valid reusable ideas exist, but most sit in namespaces that mix contract and implementation.
3. The current full resolved-config hash incorrectly makes machine paths and worker settings part
   of scientific identity.
4. `Run` is not discoverable or comparable across executions, and artifact kinds are closed.
5. The existing `TrainingRecipe` contract blocks multiple optimizers, stages, and alternating
   updates even though those are common research protocols.

No finding contradicts the requested target. The audit therefore authorizes proceeding through
Phases 2–6 while retaining the prototype commit and historical OpenSpec change in Git history.
