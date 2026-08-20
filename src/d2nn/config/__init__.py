"""Project-owned configuration composition, validation, and resolution."""

from d2nn.config.compose import compose_config
from d2nn.config.errors import ConfigError
from d2nn.config.resolve import resolve_component, resolve_config
from d2nn.config.schema import (
    as_plain_mapping,
    canonical_hash,
    canonical_json,
    experiment_from_config,
    experiment_to_config,
    save_yaml,
)
from d2nn.config.validate import validate_component_mapping, validate_config

__all__ = [
    "ConfigError",
    "as_plain_mapping",
    "canonical_hash",
    "canonical_json",
    "compose_config",
    "experiment_from_config",
    "experiment_to_config",
    "resolve_component",
    "resolve_config",
    "save_yaml",
    "validate_component_mapping",
    "validate_config",
]
