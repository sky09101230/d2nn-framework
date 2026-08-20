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
    └── system.json
```

## Manifest

The manifest records schema version, run ID, experiment fingerprint, status, timestamps, tags,
framework version, command, and provenance references. Lifecycle status is `created`, `running`,
`completed`, or `failed`.

## Metrics

Each JSONL entry is an independent `MetricRecord` with `name`, finite scalar `value`, `step`, optional
`epoch`/`split`, timestamp, and open metadata. Core never enumerates metric names or interprets
direction.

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
