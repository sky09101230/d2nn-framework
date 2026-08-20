"""Scientific Experiment identity independent of execution configuration."""

from __future__ import annotations

from d2nn.config.schema import canonical_hash, canonical_json
from d2nn.experiment.spec import ExperimentSpec


def experiment_fingerprint(spec: ExperimentSpec) -> str:
    return canonical_hash(spec.scientific_payload())


def canonical_scientific_json(spec: ExperimentSpec) -> str:
    return canonical_json(spec.scientific_payload())
