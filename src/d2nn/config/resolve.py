"""Configuration resolution and explicit registry construction."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from omegaconf import DictConfig

from d2nn.config.errors import ConfigError
from d2nn.config.schema import as_plain_mapping
from d2nn.config.validate import validate_component_mapping
from d2nn.runtime import RegistryError, RegistrySet


def resolve_config(config: Mapping[str, Any] | DictConfig) -> dict[str, Any]:
    value = as_plain_mapping(config)
    _reject_import_targets(value, path="config")
    return value


def resolve_component(
    config: Mapping[str, Any], registries: RegistrySet, *, path: str = "component"
) -> Any:
    component = validate_component_mapping(config, path=path)
    category = component["category"]
    type_name = component["type"]
    parameters = component.get("params", {})
    try:
        return registries[category].create(type_name, parameters, path=path)
    except RegistryError as exc:
        raise ConfigError(str(exc)) from exc


def _reject_import_targets(value: Any, *, path: str) -> None:
    if isinstance(value, Mapping):
        if "_target_" in value:
            raise ConfigError(f"{path} uses forbidden public key '_target_'; use a registry name")
        for key, child in value.items():
            _reject_import_targets(child, path=f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_import_targets(child, path=f"{path}[{index}]")
