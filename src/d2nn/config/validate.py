"""Framework-level validation that stops before project construction."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from d2nn.config.errors import ConfigError
from d2nn.config.schema import canonical_json


def validate_component_mapping(value: Any, *, path: str) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ConfigError(f"{path} must be a mapping")
    component = dict(value)
    category = component.get("category")
    type_name = component.get("type")
    parameters = component.get("params", {})
    if not isinstance(category, str) or not category:
        raise ConfigError(f"{path}.category must be a non-empty string")
    if not isinstance(type_name, str) or not type_name:
        raise ConfigError(f"{path}.type must be a non-empty registered type name")
    if not isinstance(parameters, Mapping):
        raise ConfigError(f"{path}.params must be a mapping")
    if "_target_" in component or "_target_" in parameters:
        raise ConfigError(f"{path} uses forbidden public key '_target_'")
    canonical_json(component)
    return component


def validate_config(config: Mapping[str, Any]) -> dict[str, Any]:
    value = dict(config)
    _reject_import_targets(value, path="config")
    canonical_json(value)
    scientific = value.get("scientific")
    execution = value.get("execution")
    recording = value.get("recording")
    if not isinstance(scientific, Mapping):
        raise ConfigError("config.scientific must be a mapping")
    if not isinstance(execution, Mapping):
        raise ConfigError("config.execution must be a mapping")
    if not isinstance(recording, Mapping):
        raise ConfigError("config.recording must be a mapping")
    return value


def _reject_import_targets(value: Any, *, path: str) -> None:
    if isinstance(value, Mapping):
        if "_target_" in value:
            raise ConfigError(f"{path} uses forbidden public key '_target_'; use a registry name")
        for key, child in value.items():
            _reject_import_targets(child, path=f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_import_targets(child, path=f"{path}[{index}]")
