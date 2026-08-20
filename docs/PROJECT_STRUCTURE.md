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
│   └── readouts/ objectives/ metrics/ training/ visualization/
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
- `src/project/visualization/`: project-specific phase, field, curve, diagnostic, and comparison
  plotting. Core supplies structured records and never assigns their scientific meaning.
- `scripts/`: thin entry points that compose config, register project components, create a Run, and
  invoke project execution.
- `tests/`: scientific component and project integration tests. Framework's own tests do not prove
  project scientific correctness.
- `runs/`: generated, ignored execution records managed through RunStore.

## Configuration rule

Configuration places stable named components under `scientific.components`, with each value using
`{category, type, params}` rather than a Python `_target_` path. Moving an implementation module
therefore need not change the public config name; each Run still records the concrete module and
class that name resolved to.
