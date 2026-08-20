# Project Structure

`project_template/` is the canonical starting layout for a research project:

```text
project/
├── configs/
│   ├── dataset/ encoder/ propagation/ modulation/ system/
│   ├── readout/ objective/ metric/ optimizer/ scheduler/ recipe/
│   └── experiment/
├── experiments/
├── src/project/
│   ├── data/ encoders/ propagation/ modulation/ models/
│   └── readouts/ objectives/ metrics/ training/
├── runs/
├── scripts/
└── tests/
```

## Ownership rules

- `configs/<category>/`: reusable project-owned configuration fragments.
- `configs/experiment/`: selections and policies composing one ExperimentSpec.
- `experiments/`: human-facing experiment notes or orchestration definitions that are not component
  implementations.
- `src/project/<category>/`: concrete research implementation. Register stable type names at project
  startup; never add them to `src/d2nn`.
- `scripts/`: thin entry points that compose config, register project components, create a Run, and
  invoke project execution.
- `tests/`: scientific component and project integration tests. Framework's own tests do not prove
  project scientific correctness.
- `runs/`: generated, ignored execution records managed through RunStore.

## Configuration rule

Configuration refers to stable `{category, type, params}` component specifications, not Python
`_target_` paths. Moving an implementation module therefore does not redefine the Experiment as long
as the project preserves the registry name and behavior.
