"""Serializable scientific experiment specification."""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ComponentSpec:
    category: str
    type: str
    params: dict[str, Any] = dataclasses.field(default_factory=dict)
    name: str | None = None

    def __post_init__(self) -> None:
        if not self.category or not self.type:
            raise ValueError("ComponentSpec category and type must be non-empty")
        if self.name is not None and not self.name:
            raise ValueError("ComponentSpec.name must be non-empty when supplied")
        _ensure_json(self.params, "ComponentSpec.params")

    def to_dict(self) -> dict[str, Any]:
        value: dict[str, Any] = {
            "category": self.category,
            "type": self.type,
            "params": self.params,
        }
        if self.name is not None:
            value["name"] = self.name
        return value

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> ComponentSpec:
        return cls(
            category=_required_string(value, "category"),
            type=_required_string(value, "type"),
            params=_mapping(value.get("params", {}), "params"),
            name=_optional_string(value.get("name"), "name"),
        )


@dataclass(frozen=True, slots=True)
class OptimizerSpec:
    name: str
    type: str
    params: dict[str, Any] = dataclasses.field(default_factory=dict)
    targets: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.name or not self.type:
            raise ValueError("OptimizerSpec name and type must be non-empty")
        if any(not target for target in self.targets):
            raise ValueError("OptimizerSpec targets must be non-empty strings")
        _ensure_json(self.params, "OptimizerSpec.params")

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "type": self.type,
            "params": self.params,
            "targets": list(self.targets),
        }

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> OptimizerSpec:
        return cls(
            name=_required_string(value, "name"),
            type=_required_string(value, "type"),
            params=_mapping(value.get("params", {}), "params"),
            targets=_string_tuple(value.get("targets", ()), "targets"),
        )


@dataclass(frozen=True, slots=True)
class SchedulerSpec:
    name: str
    type: str
    optimizer: str
    params: dict[str, Any] = dataclasses.field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name or not self.type or not self.optimizer:
            raise ValueError("SchedulerSpec name, type, and optimizer must be non-empty")
        _ensure_json(self.params, "SchedulerSpec.params")

    def to_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> SchedulerSpec:
        return cls(
            name=_required_string(value, "name"),
            type=_required_string(value, "type"),
            optimizer=_required_string(value, "optimizer"),
            params=_mapping(value.get("params", {}), "params"),
        )


@dataclass(frozen=True, slots=True)
class TrainingSpec:
    recipe: ComponentSpec
    optimizers: tuple[OptimizerSpec, ...] = ()
    schedulers: tuple[SchedulerSpec, ...] = ()
    duration: dict[str, Any] = dataclasses.field(default_factory=dict)
    stopping: dict[str, Any] = dataclasses.field(default_factory=dict)

    def __post_init__(self) -> None:
        optimizer_names = [optimizer.name for optimizer in self.optimizers]
        scheduler_names = [scheduler.name for scheduler in self.schedulers]
        if len(set(optimizer_names)) != len(optimizer_names):
            raise ValueError("TrainingSpec optimizer names must be unique")
        if len(set(scheduler_names)) != len(scheduler_names):
            raise ValueError("TrainingSpec scheduler names must be unique")
        available = set(optimizer_names)
        for scheduler in self.schedulers:
            if scheduler.optimizer not in available:
                raise ValueError(
                    f"scheduler '{scheduler.name}' references unknown optimizer "
                    f"'{scheduler.optimizer}'"
                )
        _ensure_json(self.duration, "TrainingSpec.duration")
        _ensure_json(self.stopping, "TrainingSpec.stopping")

    def to_dict(self) -> dict[str, Any]:
        return {
            "recipe": self.recipe.to_dict(),
            "optimizers": [optimizer.to_dict() for optimizer in self.optimizers],
            "schedulers": [scheduler.to_dict() for scheduler in self.schedulers],
            "duration": self.duration,
            "stopping": self.stopping,
        }

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> TrainingSpec:
        return cls(
            recipe=ComponentSpec.from_dict(_required_mapping(value, "recipe")),
            optimizers=tuple(
                OptimizerSpec.from_dict(item)
                for item in _mapping_sequence(value.get("optimizers", ()), "optimizers")
            ),
            schedulers=tuple(
                SchedulerSpec.from_dict(item)
                for item in _mapping_sequence(value.get("schedulers", ()), "schedulers")
            ),
            duration=_mapping(value.get("duration", {}), "duration"),
            stopping=_mapping(value.get("stopping", {}), "stopping"),
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ExperimentSpec:
    metadata: dict[str, Any]
    data: ComponentSpec
    encoder: ComponentSpec
    optical_system: tuple[ComponentSpec, ...]
    readout: ComponentSpec
    objective: ComponentSpec
    metrics: tuple[ComponentSpec, ...]
    training: TrainingSpec
    evaluation_policy: dict[str, Any] = dataclasses.field(default_factory=dict)
    artifact_policy: dict[str, Any] = dataclasses.field(default_factory=dict)
    execution: dict[str, Any] = dataclasses.field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.optical_system:
            raise ValueError("ExperimentSpec.optical_system requires at least one component")
        _ensure_json(self.metadata, "ExperimentSpec.metadata")
        _ensure_json(self.evaluation_policy, "ExperimentSpec.evaluation_policy")
        _ensure_json(self.artifact_policy, "ExperimentSpec.artifact_policy")
        _ensure_json(self.execution, "ExperimentSpec.execution")

    @property
    def name(self) -> str:
        value = self.metadata.get("name")
        return value if isinstance(value, str) and value else "unnamed"

    @property
    def tags(self) -> tuple[str, ...]:
        value = self.metadata.get("tags", ())
        if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
            return ()
        return tuple(tag for tag in value if isinstance(tag, str) and tag)

    def scientific_payload(self) -> dict[str, Any]:
        return {
            "data": self.data.to_dict(),
            "encoder": self.encoder.to_dict(),
            "optical_system": [component.to_dict() for component in self.optical_system],
            "readout": self.readout.to_dict(),
            "objective": self.objective.to_dict(),
            "metrics": [metric.to_dict() for metric in self.metrics],
            "training": self.training.to_dict(),
            "evaluation_policy": self.evaluation_policy,
            "artifact_policy": self.artifact_policy,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "metadata": self.metadata,
            "scientific": self.scientific_payload(),
            "execution": self.execution,
        }

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> ExperimentSpec:
        metadata = _mapping(value.get("metadata", {}), "metadata")
        scientific = _required_mapping(value, "scientific")
        return cls(
            metadata=metadata,
            data=ComponentSpec.from_dict(_required_mapping(scientific, "data")),
            encoder=ComponentSpec.from_dict(_required_mapping(scientific, "encoder")),
            optical_system=tuple(
                ComponentSpec.from_dict(item)
                for item in _mapping_sequence(
                    scientific.get("optical_system", ()), "scientific.optical_system"
                )
            ),
            readout=ComponentSpec.from_dict(_required_mapping(scientific, "readout")),
            objective=ComponentSpec.from_dict(_required_mapping(scientific, "objective")),
            metrics=tuple(
                ComponentSpec.from_dict(item)
                for item in _mapping_sequence(scientific.get("metrics", ()), "scientific.metrics")
            ),
            training=TrainingSpec.from_dict(_required_mapping(scientific, "training")),
            evaluation_policy=_mapping(
                scientific.get("evaluation_policy", {}), "scientific.evaluation_policy"
            ),
            artifact_policy=_mapping(
                scientific.get("artifact_policy", {}), "scientific.artifact_policy"
            ),
            execution=_mapping(value.get("execution", {}), "execution"),
        )


def _ensure_json(value: Any, label: str) -> None:
    try:
        json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be JSON-compatible: {exc}") from exc


def _required_string(value: Mapping[str, Any], key: str) -> str:
    item = value.get(key)
    if not isinstance(item, str) or not item:
        raise ValueError(f"{key} must be a non-empty string")
    return item


def _optional_string(value: Any, label: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value:
        raise ValueError(f"{label} must be a non-empty string when supplied")
    return value


def _mapping(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be a mapping")
    return dict(value)


def _required_mapping(value: Mapping[str, Any], key: str) -> dict[str, Any]:
    if key not in value:
        raise ValueError(f"{key} is required")
    return _mapping(value[key], key)


def _mapping_sequence(value: Any, label: str) -> tuple[dict[str, Any], ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise ValueError(f"{label} must be a sequence of mappings")
    return tuple(_mapping(item, f"{label}[{index}]") for index, item in enumerate(value))


def _string_tuple(value: Any, label: str) -> tuple[str, ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise ValueError(f"{label} must be a sequence of strings")
    items = tuple(value)
    if any(not isinstance(item, str) or not item for item in items):
        raise ValueError(f"{label} must contain non-empty strings")
    return items
