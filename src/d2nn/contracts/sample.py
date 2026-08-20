"""Task-neutral sample containers."""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class Sample:
    """One project-defined input with optional target and metadata."""

    input: Any
    target: Any = None
    metadata: dict[str, Any] = dataclasses.field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Batch:
    """An explicit collection of samples when a project needs item boundaries."""

    samples: tuple[Sample, ...]
    metadata: dict[str, Any] = dataclasses.field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.samples:
            raise ValueError("Batch requires at least one Sample")
        if not all(isinstance(sample, Sample) for sample in self.samples):
            raise TypeError("Batch.samples must contain only Sample instances")
