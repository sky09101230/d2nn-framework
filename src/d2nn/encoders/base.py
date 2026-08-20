"""Encoder contract."""

from __future__ import annotations

from abc import ABC, abstractmethod

from torch import nn

from d2nn.contracts import Sample
from d2nn.fields import Field


class Encoder(nn.Module, ABC):
    @abstractmethod
    def forward(self, sample: Sample) -> Field:
        """Interpret a sample as a validated optical field."""
