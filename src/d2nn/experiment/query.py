"""Structured Run filters."""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from d2nn.experiment.run import Run


@dataclass(frozen=True, slots=True)
class RunQuery:
    experiment_fingerprint: str | None = None
    tags: frozenset[str] = frozenset()
    statuses: frozenset[str] = frozenset()
    config_equals: dict[str, Any] = dataclasses.field(default_factory=dict)

    def matches(self, run: Run) -> bool:
        if (
            self.experiment_fingerprint is not None
            and run.experiment_fingerprint != self.experiment_fingerprint
        ):
            return False
        if self.statuses and run.status not in self.statuses:
            return False
        run_tags = set(run.spec.tags)
        if self.tags and not self.tags.issubset(run_tags):
            return False
        return all(
            _dotted_value(run.resolved_config, path, missing=_MISSING) == expected
            for path, expected in self.config_equals.items()
        )


_MISSING = object()


def _dotted_value(value: Mapping[str, Any], path: str, *, missing: Any) -> Any:
    if not path:
        return missing
    current: Any = value
    for part in path.split("."):
        if not isinstance(current, Mapping) or part not in current:
            return missing
        current = current[part]
    return current
