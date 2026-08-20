# Run Format

Each Run is a unique directory under a project-selected runs root:

```text
<run_id>/
├── experiment.yaml
├── resolved_config.yaml
├── manifest.json
├── summary.json                 # after completion when supplied
├── metrics/
│   └── records.jsonl
├── checkpoints/                # serialization is project-owned
├── artifacts/
│   ├── records.jsonl
│   └── files/                  # managed artifact payloads
└── provenance/
    ├── git.json
    ├── environment.json
    ├── system.json
    └── components.json
```

`experiment.yaml` and `resolved_config.yaml` contain separate `scientific`, `execution`, and
`recording` mappings. Only `scientific` contributes to the experiment fingerprint.

## Manifest

The manifest records schema version, run ID, experiment fingerprint, status, timestamps, tags,
framework version, command, and provenance references. Lifecycle status is `created`, `running`,
`completed`, or `failed`.

`components.json` maps resolved config paths to the registry category/name, registration source, and
the actual resolved object's module, class name, and qualified class name. `RunStore.create` accepts
the result of `RegistrySet.resolution_manifest()`; the file is present but empty when capture occurs
before any component resolution.

## Metrics

Each JSONL entry is an independent `MetricRecord` with `name`, finite scalar `value`, `step`, optional
`epoch`/`split`, timestamp, and open metadata. Core never enumerates metric names or interprets
direction. Core also does not require a sample-level `sample + output -> float` computation: projects
may emit records after batch-, epoch-, dataset-, or externally scoped evaluation.

## Artifacts

Each JSONL entry is an `ArtifactRecord` with `name`, open `kind`, managed relative `path`, optional
`step`/`split`/`producer`, timestamp, and open metadata. Projects may define any artifact kind. Core
only validates safe paths and record integrity.

## Checkpoints

The directory is managed, but checkpoint content is project-owned. Framework does not assume one
model, one optimizer, PyTorch state dictionaries, or a fixed suffix.

## Durability and concurrency

Manifests and summaries are replaced atomically within one process; metric and artifact indexes are
append-only JSONL. Concurrent multi-process writers are not guaranteed in v0.1.
