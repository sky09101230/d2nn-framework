"""Plain serialization and canonical configuration helpers."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from omegaconf import DictConfig, OmegaConf

from d2nn.config.errors import ConfigError


def as_plain_mapping(config: Mapping[str, Any] | DictConfig) -> dict[str, Any]:
    omega = config if isinstance(config, DictConfig) else OmegaConf.create(dict(config))
    value = OmegaConf.to_container(omega, resolve=True)
    if not isinstance(value, dict):
        raise ConfigError("configuration root must be a mapping")
    plain = cast(dict[str, Any], value)
    canonical_json(plain)
    return plain


def canonical_json(config: Mapping[str, Any]) -> str:
    try:
        return json.dumps(
            config,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"configuration is not canonical JSON data: {exc}") from exc


def canonical_hash(config: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_json(config).encode("utf-8")).hexdigest()


def save_yaml(config: Mapping[str, Any], path: str | Path) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    OmegaConf.save(OmegaConf.create(as_plain_mapping(config)), destination)


def experiment_from_config(config: Mapping[str, Any] | DictConfig) -> Any:
    from d2nn.experiment import ExperimentSpec

    return ExperimentSpec.from_dict(as_plain_mapping(config))


def experiment_to_config(spec: Any) -> dict[str, Any]:
    from d2nn.experiment import ExperimentSpec

    if not isinstance(spec, ExperimentSpec):
        raise TypeError("spec must be an ExperimentSpec")
    return spec.to_dict()
