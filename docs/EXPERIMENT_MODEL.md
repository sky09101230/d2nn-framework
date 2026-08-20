# Experiment Model

## Component

A Component is project-owned scientific behavior: a data provider, encoder, optical operator,
readout, objective, metric, or recipe. Framework defines its boundary and registry reference but not
the algorithm.

## Experiment

An Experiment is a serializable scientific definition containing component references, parameters,
training configuration, evaluation policy, and artifact policy. It exists before components are
constructed.

ExperimentSpec separates:

- `metadata`: human labels, description, and tags;
- `scientific`: component and policy choices that define the scientific comparison;
- `execution`: seed, local paths, workers, device, launcher, and other execution details.

The canonical `scientific` payload alone produces `experiment_fingerprint`. Changing a component or
scientific policy changes the fingerprint. Moving data, changing a runs root, worker count, device,
or seed does not.

## Run

A Run is one real execution of an Experiment. It has a unique `run_id`, records the shared
experiment fingerprint, and captures resolved execution config plus Git/environment/system
provenance. One Experiment can therefore have many Runs across seeds, devices, and machines.

```text
Component references ─┐
Scientific policies ──┼─> ExperimentSpec ─> experiment_fingerprint
                      │                         │
Execution config ─────┘                         ├─> Run A (seed 1, machine X)
                                                └─> Run B (seed 2, machine Y)
```

Run comparison reports facts—config/provenance differences, aligned shared metrics, and shared
artifact keys. It does not infer which metric is better or choose a winning experiment.
