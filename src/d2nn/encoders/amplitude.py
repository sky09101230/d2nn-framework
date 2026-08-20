"""Amplitude-based sample encoders."""

from __future__ import annotations

from typing import Literal

import torch

from d2nn.contracts import Sample
from d2nn.encoders.base import Encoder
from d2nn.fields import Field


class AmplitudeEncoder(Encoder):
    """Interpret non-negative input as amplitude or as optical intensity."""

    def __init__(
        self,
        wavelength: float,
        spacing: tuple[float, float] | list[float],
        *,
        mapping: Literal["amplitude", "sqrt_intensity"],
    ) -> None:
        super().__init__()
        if mapping not in {"amplitude", "sqrt_intensity"}:
            raise ValueError("mapping must be 'amplitude' or 'sqrt_intensity'")
        self.wavelength = float(wavelength)
        self.spacing = (float(spacing[0]), float(spacing[1]))
        self.mapping = mapping

    def forward(self, sample: Sample) -> Field:
        values = sample.input
        if values.ndim == 2:
            values = values.unsqueeze(0).unsqueeze(0)
        elif values.ndim == 3:
            values = values.unsqueeze(1)
        elif values.ndim != 4 or values.shape[1] != 1:
            raise ValueError("AmplitudeEncoder expects [H,W], [B,H,W], or [B,1,H,W]")
        if values.is_complex():
            raise TypeError("AmplitudeEncoder input must be real-valued")
        values = values.to(dtype=torch.float32) if not values.is_floating_point() else values
        if bool(torch.any(values < 0)):
            raise ValueError("AmplitudeEncoder input must be non-negative")
        amplitude = values if self.mapping == "amplitude" else torch.sqrt(values)
        data = torch.complex(amplitude, torch.zeros_like(amplitude))
        return Field(data, wavelength=self.wavelength, spacing=self.spacing)
