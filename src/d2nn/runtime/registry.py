"""Category-scoped registries for project-owned component factories."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from typing import Any


class RegistryError(ValueError):
    """A stable, path-aware component registration or resolution error."""


@dataclass(frozen=True, slots=True)
class Registration:
    factory: Callable[..., Any]
    source: str


class Registry:
    def __init__(self, category: str) -> None:
        if not category:
            raise ValueError("registry category must be non-empty")
        self.category = category
        self._entries: dict[str, Registration] = {}

    def register(
        self,
        name: str,
        factory: Callable[..., Any],
        *,
        source: str = "project",
        override: bool = False,
    ) -> None:
        if not name or not callable(factory) or not source:
            raise ValueError("registry entries require name, callable factory, and source")
        if name in self._entries and not override:
            raise RegistryError(f"duplicate {self.category} type '{name}'")
        self._entries[name] = Registration(factory=factory, source=source)

    def create(
        self,
        name: str,
        parameters: Mapping[str, Any] | None = None,
        *,
        path: str | None = None,
    ) -> Any:
        label = path or self.category
        if not name:
            raise RegistryError(f"{label}.type must be a non-empty registered type name")
        registration = self._entries.get(name)
        if registration is None:
            available = ", ".join(sorted(self._entries)) or "<none>"
            raise RegistryError(
                f"{label}.type unknown {self.category} '{name}'; available: {available}"
            )
        try:
            return registration.factory(**dict(parameters or {}))
        except (TypeError, ValueError) as exc:
            raise RegistryError(f"{label} invalid {self.category} '{name}': {exc}") from exc

    def registration(self, name: str) -> Registration:
        try:
            return self._entries[name]
        except KeyError as exc:
            raise RegistryError(f"unknown {self.category} type '{name}'") from exc

    def __contains__(self, name: object) -> bool:
        return name in self._entries

    def __iter__(self) -> Iterator[str]:
        return iter(self._entries)


class RegistrySet:
    def __init__(self, categories: Iterable[str] = ()) -> None:
        self._registries: dict[str, Registry] = {}
        for category in categories:
            self.add(category)

    def add(self, category: str) -> Registry:
        if category in self._registries:
            raise RegistryError(f"duplicate registry category '{category}'")
        registry = Registry(category)
        self._registries[category] = registry
        return registry

    def ensure(self, category: str) -> Registry:
        return self._registries.get(category) or self.add(category)

    def __getitem__(self, category: str) -> Registry:
        try:
            return self._registries[category]
        except KeyError as exc:
            raise RegistryError(f"unknown registry category '{category}'") from exc

    def categories(self) -> tuple[str, ...]:
        return tuple(self._registries)
