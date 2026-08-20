# Experiment Model

## Component

A Component is project-owned scientific behavior: a data provider, encoder, optical operator,
readout, objective, metric, or recipe. Framework defines its boundary and registry reference but not
the algorithm.

## Experiment

An Experiment is a serializable definition containing arbitrary named component references,
scientific parameters and protocol, execution environment, and recording policy. It exists before
components are constructed. The component mapping may contain multiple systems or objectives, or
peer roles such as `generator` and `scorer`; Framework does not infer their wiring.

ExperimentSpec separates:

- `metadata`: human labels, description, and tags;
- `scientific`: named components, training/evaluation protocol, and parameters that define the
  scientific comparison;
- `execution`: seed, local data paths, workers, device, launcher, and other execution details;
- `recording`: metric/log/checkpoint/artifact/visualization persistence and retention policy.

The canonical `scientific` payload alone produces `experiment_fingerprint`. Changing a component or
scientific policy changes the fingerprint. Moving data, changing a runs root, worker count, device,
seed, or any recording policy does not.

`TaskModel` remains a convenience for the common encoder → optical system → readout flow. It is not
the shape of `ExperimentSpec` and does not prevent projects from constructing other component graphs.

## Run

A Run is one real execution of an Experiment. It has a unique `run_id`, records the shared
experiment fingerprint, and captures resolved config plus Git/environment/system and component
resolution provenance. The latter maps each resolved config path and registry name to the concrete
source, module, class, and qualname used for that Run. One Experiment can therefore have many Runs
across seeds, devices, machines, and recording policies.

```text
Named components ─────┐
Scientific protocol ─┴─> scientific ─> experiment_fingerprint
Execution environment ─> execution  ─┐
Recording policy ───────> recording  ─┴─> Run A / Run B / ...
```

Run comparison reports scientific, execution, recording, and provenance differences separately,
plus aligned `shared_metrics` and `shared_artifacts`. It does not infer which metric is better or
choose a winning experiment.
