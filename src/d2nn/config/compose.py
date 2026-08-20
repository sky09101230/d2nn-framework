"""Deterministic composition of project-owned grouped configuration."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from omegaconf import DictConfig, OmegaConf

from d2nn.config.errors import ConfigError
from d2nn.config.resolve import resolve_config


def compose_config(
    config_root: str | Path,
    experiment: str | Path,
    overrides: Sequence[str] = (),
) -> dict[str, Any]:
    root = Path(config_root)
    experiment_config = _load_mapping(_experiment_path(root, experiment))
    defaults = experiment_config.pop("defaults", [])
    if not isinstance(defaults, list):
        raise ConfigError("experiment.defaults must be a list")

    composed = _merge_mappings(OmegaConf.create({}))
    for index, selection in enumerate(defaults):
        if not isinstance(selection, Mapping) or len(selection) != 1:
            raise ConfigError(f"experiment.defaults[{index}] must select exactly one group")
        group, option = next(iter(selection.items()))
        if not isinstance(group, str) or not group or not isinstance(option, str) or not option:
            raise ConfigError(f"experiment.defaults[{index}] group and option must be strings")
        fragment = _load_mapping(root / group / f"{option}.yaml")
        if group not in fragment:
            fragment = {group: fragment}
        composed = _merge_mappings(composed, OmegaConf.create(fragment))

    composed = _merge_mappings(composed, OmegaConf.create(experiment_config))
    if overrides:
        composed = _merge_mappings(composed, OmegaConf.from_dotlist(list(overrides)))
    return resolve_config(composed)


def _experiment_path(root: Path, experiment: str | Path) -> Path:
    requested = Path(experiment)
    if requested.suffix:
        return requested if requested.is_absolute() else root / requested
    return root / "experiment" / f"{requested}.yaml"


def _load_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"configuration file not found: {path}")
    loaded = OmegaConf.load(path)
    if not isinstance(loaded, DictConfig):
        raise ConfigError(f"configuration root must be a mapping: {path}")
    value = OmegaConf.to_container(loaded, resolve=False)
    if not isinstance(value, dict):
        raise ConfigError(f"configuration root must be a mapping: {path}")
    return cast(dict[str, Any], value)


def _merge_mappings(*configs: Any) -> DictConfig:
    merged = OmegaConf.merge(*configs)
    if not isinstance(merged, DictConfig):
        raise ConfigError("configuration composition must preserve a mapping root")
    return merged
