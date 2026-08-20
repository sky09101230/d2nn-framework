"""Category-scoped component registries."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from typing import Any


class ConfigError(ValueError):
    """A configuration error with a stable path to the failing value."""


@dataclass(frozen=True, slots=True)
class Registration:
    factory: Callable[..., Any]
    source: str


class ComponentRegistry:
    def __init__(self, category: str) -> None:
        self.category = category
        self._entries: dict[str, Registration] = {}

    def register(
        self,
        name: str,
        factory: Callable[..., Any],
        *,
        source: str = "framework",
        override: bool = False,
    ) -> None:
        if not name or not callable(factory):
            raise ValueError("registry entries require a non-empty name and callable factory")
        if name in self._entries and not override:
            raise ConfigError(f"duplicate {self.category} type '{name}'")
        self._entries[name] = Registration(factory=factory, source=source)

    def create(self, config: Mapping[str, Any], *, path: str) -> Any:
        type_name = config.get("type")
        if not isinstance(type_name, str) or not type_name:
            raise ConfigError(f"{path}.type must be a non-empty registered type name")
        registration = self._entries.get(type_name)
        if registration is None:
            available = ", ".join(sorted(self._entries)) or "<none>"
            raise ConfigError(
                f"{path}.type unknown {self.category} '{type_name}'; available: {available}"
            )
        parameters = {key: value for key, value in config.items() if key != "type"}
        try:
            return registration.factory(**parameters)
        except (TypeError, ValueError) as exc:
            raise ConfigError(f"{path} invalid {self.category} '{type_name}': {exc}") from exc

    def source_for(self, name: str) -> str:
        try:
            return self._entries[name].source
        except KeyError as exc:
            raise ConfigError(f"unknown {self.category} type '{name}'") from exc

    def __contains__(self, name: object) -> bool:
        return name in self._entries

    def __iter__(self) -> Iterator[str]:
        return iter(self._entries)


class RegistrySet:
    def __init__(self, categories: tuple[str, ...]) -> None:
        self._registries = {category: ComponentRegistry(category) for category in categories}

    def __getitem__(self, category: str) -> ComponentRegistry:
        try:
            return self._registries[category]
        except KeyError as exc:
            raise ConfigError(f"unknown registry category '{category}'") from exc

    def categories(self) -> tuple[str, ...]:
        return tuple(self._registries)
