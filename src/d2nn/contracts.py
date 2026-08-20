"""Task-facing value objects shared across framework layers."""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import Any

from torch import Tensor

from d2nn.fields import Field


@dataclass(slots=True)
class Sample:
    """A model input whose optical interpretation is intentionally unspecified."""

    input: Tensor
    target: Tensor | None = None
    metadata: dict[str, Any] = dataclasses.field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.input, Tensor):
            raise TypeError("Sample.input must be a torch.Tensor")
        if self.target is not None and not isinstance(self.target, Tensor):
            raise TypeError("Sample.target must be a torch.Tensor or None")


@dataclass(slots=True)
class OutputBundle:
    """Structured task output independent of a particular readout type."""

    prediction: Tensor | None = None
    field: Field | None = None
    measurement: Tensor | None = None
    aux: dict[str, Any] = dataclasses.field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.prediction is None and self.field is None and self.measurement is None:
            raise ValueError("OutputBundle requires prediction, field, or measurement")


@dataclass(slots=True)
class LossBundle:
    """A differentiable total loss plus named component losses."""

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


@dataclass(slots=True)
class TrainingStepResult:
    outputs: OutputBundle
    losses: LossBundle
    metrics: dict[str, Tensor]

    def detached_metrics(self) -> dict[str, float]:
        return {name: float(value.detach()) for name, value in self.metrics.items()}
