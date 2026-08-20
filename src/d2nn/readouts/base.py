"""Readout contract."""

from __future__ import annotations

from abc import ABC, abstractmethod

from torch import nn

from d2nn.contracts import OutputBundle
from d2nn.fields import Field


class Readout(nn.Module, ABC):
    @abstractmethod
    def forward(self, field: Field) -> OutputBundle:
        """Convert a physical field into task-facing outputs."""
