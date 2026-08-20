"""Open output and loss containers."""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import Any

from torch import Tensor

from d2nn.contracts.field import Field


@dataclass(slots=True)
class OutputBundle:
    """Task-neutral named outputs with optional primary value and optical field."""

    values: dict[str, Any] = dataclasses.field(default_factory=dict)
    primary: Any = None
    field: Field | None = None
    metadata: dict[str, Any] = dataclasses.field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.primary is None and self.field is None and not self.values:
            raise ValueError("OutputBundle requires a primary value, field, or named value")
        if any(not isinstance(name, str) or not name for name in self.values):
            raise ValueError("OutputBundle value names must be non-empty strings")


@dataclass(slots=True)
class LossBundle:
    """A differentiable total loss plus project-defined named components."""

    total: Tensor
    components: dict[str, Tensor] = dataclasses.field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.total, Tensor) or self.total.numel() != 1:
            raise ValueError("LossBundle.total must be a scalar Tensor")
        if self.total.is_complex():
            raise TypeError("LossBundle.total must be real-valued")
        for name, value in self.components.items():
            if not name or not isinstance(value, Tensor) or value.numel() != 1:
                raise ValueError("LossBundle components must be named scalar Tensors")

    def detached(self) -> dict[str, float]:
        values = {name: float(value.detach()) for name, value in self.components.items()}
        values["total"] = float(self.total.detach())
        return values
