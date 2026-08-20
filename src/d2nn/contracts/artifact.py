"""Open artifact records."""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True, slots=True)
class ArtifactRecord:
    name: str
    kind: str
    path: str
    step: int | None = None
    split: str | None = None
    producer: str | None = None
    metadata: dict[str, Any] = dataclasses.field(default_factory=dict)
    timestamp: str = dataclasses.field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def __post_init__(self) -> None:
        if not self.name or not self.kind or not self.path:
            raise ValueError("ArtifactRecord name, kind, and path must be non-empty")
        if self.step is not None and self.step < 0:
            raise ValueError("ArtifactRecord.step must be non-negative")
        try:
            json.dumps(self.metadata, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"ArtifactRecord.metadata must be JSON-compatible: {exc}") from exc

    def to_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> ArtifactRecord:
        return cls(**dict(value))
