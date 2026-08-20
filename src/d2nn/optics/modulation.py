"""Optical modulation operators."""

from __future__ import annotations

from collections.abc import Sequence

import torch
from torch import Tensor, nn

from d2nn.fields import Field
from d2nn.optics.base import OpticalOperator


class PhaseOnlyModulator(OpticalOperator):
    """Multiply a field by a unit-amplitude complex phase transmission."""

    trace_name = "phase_only"

    def __init__(
        self,
        shape: Sequence[int],
        *,
        initial_phase: float | Tensor = 0.0,
        trainable: bool = True,
    ) -> None:
        super().__init__()
        if len(shape) != 2 or any(int(size) <= 0 for size in shape):
            raise ValueError("shape must contain positive (H, W) values")
        target_shape = (int(shape[0]), int(shape[1]))
        if isinstance(initial_phase, Tensor):
            phase = initial_phase.detach().clone().to(dtype=torch.float32)
            if tuple(phase.shape) != target_shape:
                raise ValueError("initial_phase shape must match configured (H, W)")
        else:
            phase = torch.full(target_shape, float(initial_phase), dtype=torch.float32)
        if trainable:
            self.phase = nn.Parameter(phase)
        else:
            self.register_buffer("phase", phase)
        self.trainable = bool(trainable)

    def forward(self, field: Field) -> Field:
        self.validate_field(field, scalar_only=True)
        if tuple(field.shape[-2:]) != tuple(self.phase.shape):
            raise ValueError("PhaseOnlyModulator phase shape does not match Field spatial shape")
        phase = self.phase.to(device=field.device, dtype=field.data.real.dtype)
        transmission = torch.polar(torch.ones_like(phase), phase)
        return Field(
            field.data * transmission,
            wavelength=field.wavelength,
            spacing=field.spacing,
        )
