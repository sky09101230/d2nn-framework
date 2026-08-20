"""Physical field semantics around a PyTorch complex tensor."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import torch
from torch import Tensor


@dataclass(frozen=True, slots=True)
class Field:
    """A complex field on a uniformly sampled plane.

    Wavelength and spacing use SI units. Scientific propagation and modulation behavior belongs to
    project-owned components, not this semantic container.
    """

    data: Tensor
    wavelength: float
    spacing: tuple[float, float]

    def __post_init__(self) -> None:
        if not isinstance(self.data, Tensor):
            raise TypeError("Field.data must be a torch.Tensor")
        if self.data.ndim != 4:
            raise ValueError("Field.data must have rank 4 with axes [B, C, H, W]")
        if not self.data.is_complex():
            raise TypeError("Field.data must use a complex dtype")
        if any(size <= 0 for size in self.data.shape):
            raise ValueError("Field.data dimensions must all be positive")
        if not _is_positive_finite(self.wavelength):
            raise ValueError("Field.wavelength must be a positive finite SI value")
        if len(self.spacing) != 2 or not all(_is_positive_finite(v) for v in self.spacing):
            raise ValueError("Field.spacing must be positive finite (dy, dx) SI values")

    @property
    def shape(self) -> torch.Size:
        return self.data.shape

    @property
    def device(self) -> torch.device:
        return self.data.device

    @property
    def dtype(self) -> torch.dtype:
        return self.data.dtype

    @property
    def amplitude(self) -> Tensor:
        return self.data.abs()

    @property
    def phase(self) -> Tensor:
        return torch.angle(self.data)

    @property
    def intensity(self) -> Tensor:
        return self.data.abs().square()

    def intensity_sum(self) -> Tensor:
        """Return the unweighted sum of sampled intensity over the spatial axes."""

        return self.intensity.sum(dim=(-2, -1))

    def area_integrated_intensity(self) -> Tensor:
        """Return sampled intensity integrated with pixel area ``dy * dx``.

        This is not necessarily physical power in watts; projects own field normalization and medium
        conventions.
        """

        dy, dx = self.spacing
        return self.intensity_sum() * (dy * dx)

    def to(self, *args: Any, **kwargs: Any) -> Field:
        requested_dtype = kwargs.get("dtype")
        for argument in args:
            if isinstance(argument, torch.dtype):
                requested_dtype = argument
            elif isinstance(argument, Tensor):
                requested_dtype = argument.dtype
        if isinstance(requested_dtype, torch.dtype) and not requested_dtype.is_complex:
            raise TypeError("Field.to(...) must preserve a complex dtype")
        moved = self.data.to(*args, **kwargs)
        if not moved.is_complex():
            raise TypeError("Field.to(...) must preserve a complex dtype")
        return Field(moved, wavelength=self.wavelength, spacing=self.spacing)


def _is_positive_finite(value: object) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(float(value)) and float(value) > 0
