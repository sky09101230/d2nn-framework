"""OmegaConf-backed configuration composition and canonical hashing."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from omegaconf import DictConfig, OmegaConf

from d2nn.config.registry import ConfigError


def load_config(path: str | Path, overrides: Sequence[str] = ()) -> dict[str, Any]:
    base = OmegaConf.load(Path(path))
    if not isinstance(base, DictConfig):
        raise ConfigError("experiment configuration root must be a mapping")
    if overrides:
        base = OmegaConf.merge(base, OmegaConf.from_dotlist(list(overrides)))
    if not isinstance(base, DictConfig):
        raise ConfigError("experiment overrides must preserve a mapping root")
    return resolve_config(base)


def resolve_config(config: Mapping[str, Any] | DictConfig) -> dict[str, Any]:
    omega = config if isinstance(config, DictConfig) else OmegaConf.create(dict(config))
    resolved = OmegaConf.to_container(omega, resolve=True)
    if not isinstance(resolved, dict):
        raise ConfigError("experiment configuration root must be a mapping")
    typed = cast(dict[str, Any], resolved)
    _reject_import_targets(typed, path="config")
    canonical_json(typed)
    return typed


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
        raise ConfigError(f"resolved config is not canonical JSON data: {exc}") from exc


def config_hash(config: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_json(config).encode("utf-8")).hexdigest()


def _reject_import_targets(value: Any, *, path: str) -> None:
    if isinstance(value, Mapping):
        if "_target_" in value:
            raise ConfigError(
                f"{path} uses forbidden public key '_target_'; use a stable type name"
            )
        for key, child in value.items():
            _reject_import_targets(child, path=f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_import_targets(child, path=f"{path}[{index}]")
