"""Metric interfaces and open scalar records."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


class Metric:
    """Optional marker for project-owned metric implementations.

    Core does not prescribe whether a metric operates per sample, batch, epoch, dataset, or external
    evaluation. Projects emit scalar observations through MetricRecord and MetricCollection.
    """


@dataclass(frozen=True, slots=True)
class MetricRecord:
    name: str
    value: float
    step: int
    epoch: int | None = None
    split: str | None = None
    metadata: dict[str, Any] = dataclasses.field(default_factory=dict)
    timestamp: str = dataclasses.field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("MetricRecord.name must be non-empty")
        if not math.isfinite(float(self.value)):
            raise ValueError("MetricRecord.value must be finite")
        if self.step < 0 or self.epoch is not None and self.epoch < 0:
            raise ValueError("MetricRecord step/epoch must be non-negative")
        _ensure_json_mapping(self.metadata, "MetricRecord.metadata")

    def to_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> MetricRecord:
        return cls(**dict(value))


def _ensure_json_mapping(value: Mapping[str, Any], label: str) -> None:
    import json

    try:
        json.dumps(dict(value), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be JSON-compatible: {exc}") from exc
