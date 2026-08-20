"""Visualization-neutral comparison of persisted Runs."""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from d2nn.contracts import ArtifactRecord, MetricRecord
from d2nn.experiment.run import Run


@dataclass(frozen=True, slots=True)
class FieldDifference:
    path: str
    values: dict[str, Any]


@dataclass(frozen=True, slots=True)
class MetricComparison:
    name: str
    histories: dict[str, tuple[MetricRecord, ...]]
    common_coordinates: tuple[tuple[int, int | None, str | None], ...]


@dataclass(frozen=True, slots=True)
class ArtifactComparison:
    name: str
    kind: str
    records: dict[str, tuple[ArtifactRecord, ...]]


@dataclass(frozen=True, slots=True)
class CompareResult:
    run_ids: tuple[str, ...]
    experiment_metadata: dict[str, dict[str, Any]]
    scientific_differences: tuple[FieldDifference, ...]
    execution_differences: tuple[FieldDifference, ...]
    recording_differences: tuple[FieldDifference, ...]
    provenance_differences: tuple[FieldDifference, ...]
    shared_metrics: tuple[MetricComparison, ...]
    shared_artifacts: tuple[ArtifactComparison, ...]

    def to_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)


def compare_runs(runs: Sequence[Run]) -> CompareResult:
    selected = tuple(runs)
    if len(selected) < 2:
        raise ValueError("compare_runs requires at least two Runs")
    run_ids = tuple(run.run_id for run in selected)
    if len(set(run_ids)) != len(run_ids):
        raise ValueError("compare_runs requires distinct Runs")

    scientific = {run.run_id: _flatten(_config_domain(run, "scientific")) for run in selected}
    execution = {run.run_id: _flatten(_config_domain(run, "execution")) for run in selected}
    recording = {run.run_id: _flatten(_config_domain(run, "recording")) for run in selected}
    provenance = {run.run_id: _flatten(run.provenance()) for run in selected}
    metrics = {run.run_id: run.metrics.load() for run in selected}
    artifacts = {run.run_id: run.artifacts.load() for run in selected}

    return CompareResult(
        run_ids=run_ids,
        experiment_metadata={run.run_id: dict(run.spec.metadata) for run in selected},
        scientific_differences=_differences(scientific),
        execution_differences=_differences(execution),
        recording_differences=_differences(recording),
        provenance_differences=_differences(provenance),
        shared_metrics=_compare_metrics(metrics),
        shared_artifacts=_compare_artifacts(artifacts),
    )


def _config_domain(run: Run, name: str) -> Mapping[str, Any]:
    value = run.resolved_config.get(name, {})
    if not isinstance(value, Mapping):
        raise ValueError(f"Run '{run.run_id}' resolved config domain '{name}' must be a mapping")
    return value


def _flatten(value: Any, path: str = "") -> dict[str, Any]:
    if isinstance(value, Mapping):
        flattened: dict[str, Any] = {}
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            flattened.update(_flatten(child, child_path))
        return flattened
    if isinstance(value, list):
        flattened = {}
        for index, child in enumerate(value):
            flattened.update(_flatten(child, f"{path}[{index}]"))
        return flattened
    return {path: value}


def _differences(values: Mapping[str, Mapping[str, Any]]) -> tuple[FieldDifference, ...]:
    paths = sorted(set().union(*(mapping.keys() for mapping in values.values())))
    differences: list[FieldDifference] = []
    for path in paths:
        by_run = {run_id: mapping.get(path, "<missing>") for run_id, mapping in values.items()}
        serialized = {repr(value) for value in by_run.values()}
        if len(serialized) > 1:
            differences.append(FieldDifference(path=path, values=by_run))
    return tuple(differences)


def _compare_metrics(
    values: Mapping[str, tuple[MetricRecord, ...]],
) -> tuple[MetricComparison, ...]:
    name_sets = [{record.name for record in records} for records in values.values()]
    common_names = set.intersection(*name_sets) if name_sets else set()
    comparisons: list[MetricComparison] = []
    for name in sorted(common_names):
        histories = {
            run_id: tuple(record for record in records if record.name == name)
            for run_id, records in values.items()
        }
        coordinate_sets = [
            {(record.step, record.epoch, record.split) for record in records}
            for records in histories.values()
        ]
        common = set.intersection(*coordinate_sets) if coordinate_sets else set()
        coordinates = tuple(
            sorted(
                common,
                key=lambda item: (
                    item[0],
                    item[1] if item[1] is not None else -1,
                    item[2] or "",
                ),
            )
        )
        comparisons.append(MetricComparison(name, histories, coordinates))
    return tuple(comparisons)


def _compare_artifacts(
    values: Mapping[str, tuple[ArtifactRecord, ...]],
) -> tuple[ArtifactComparison, ...]:
    key_sets = [{(record.name, record.kind) for record in records} for records in values.values()]
    common_keys = set.intersection(*key_sets) if key_sets else set()
    comparisons: list[ArtifactComparison] = []
    for name, kind in sorted(common_keys):
        records = {
            run_id: tuple(
                record for record in run_records if (record.name, record.kind) == (name, kind)
            )
            for run_id, run_records in values.items()
        }
        comparisons.append(ArtifactComparison(name, kind, records))
    return tuple(comparisons)
