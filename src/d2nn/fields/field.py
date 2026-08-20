"""Physical field semantics around a PyTorch complex tensor."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import torch
from torch import Tensor


@dataclass(frozen=True, slots=True)
class Field:
    """A single-wavelength complex field on a uniformly sampled plane.

    ``wavelength`` and ``spacing`` use SI units. Propagation distance belongs to a
    propagation operator, not to this value object.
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

    def power(self) -> Tensor:
        """Return spatially integrated intensity while preserving B and C axes."""

        return self.intensity.sum(dim=(-2, -1))

    def to(self, *args: Any, **kwargs: Any) -> Field:
        """Return a field whose tensor follows ``torch.Tensor.to`` semantics."""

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
