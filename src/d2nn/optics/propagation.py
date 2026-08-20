"""Free-space propagation operators."""

from __future__ import annotations

import math

import torch

from d2nn.fields import Field
from d2nn.optics.base import OpticalOperator


class AngularSpectrumPropagation(OpticalOperator):
    """Band-limited angular-spectrum propagation on the input sampling grid."""

    trace_name = "asm"

    def __init__(self, distance: float) -> None:
        super().__init__()
        if not math.isfinite(distance):
            raise ValueError("distance must be finite")
        self.distance = float(distance)

    def forward(self, field: Field) -> Field:
        self.validate_field(field, scalar_only=True)
        data = field.data
        height, width = data.shape[-2:]
        real_dtype = data.real.dtype
        dy, dx = field.spacing

        fy = torch.fft.fftfreq(height, d=dy, device=data.device, dtype=real_dtype)
        fx = torch.fft.fftfreq(width, d=dx, device=data.device, dtype=real_dtype)
        grid_y, grid_x = torch.meshgrid(fy, fx, indexing="ij")
        radicand = 1.0 - (field.wavelength * grid_x).square() - (field.wavelength * grid_y).square()
        propagating = radicand >= 0
        longitudinal = torch.sqrt(torch.clamp(radicand, min=0.0))
        phase = (2.0 * math.pi / field.wavelength) * self.distance * longitudinal
        transfer = torch.polar(torch.ones_like(phase), phase) * propagating
        output = torch.fft.ifft2(torch.fft.fft2(data) * transfer)
        return Field(output, wavelength=field.wavelength, spacing=field.spacing)
