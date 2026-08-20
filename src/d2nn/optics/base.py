"""Base contract for optical operators."""

from __future__ import annotations

from abc import ABC, abstractmethod

from torch import nn

from d2nn.fields import Field


class OpticalOperator(nn.Module, ABC):
    """A differentiable ``Field -> Field`` transformation."""

    trace_name = "operator"

    def validate_field(self, field: Field, *, scalar_only: bool = False) -> None:
        if not isinstance(field, Field):
            raise TypeError(f"{type(self).__name__} expects a Field")
        if scalar_only and field.shape[1] != 1:
            raise ValueError(f"{type(self).__name__} supports only scalar fields with C=1")

    @abstractmethod
    def forward(self, field: Field) -> Field:
        """Transform a valid field and return a valid field."""
