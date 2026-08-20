# Research Project Template

Copy this directory when starting or migrating a D2NN research project. All scientific
implementations live under `src/project`; grouped configuration refers to their stable registry
names; scripts compose an ExperimentSpec and create Runs under `runs/`.

The empty directories are intentional. Fill them with the project's own dataset, algorithms, task,
metrics, and training protocol. Do not copy those implementations into Framework Core.
Project-specific phase, field, curve, diagnostic, and Run-comparison plots belong under
`src/project/visualization/`.

See the repository's `docs/PROJECT_STRUCTURE.md` and `docs/EXPERIMENT_MODEL.md` for ownership and
identity rules.
