"""Metric contract."""

from __future__ import annotations

from abc import ABC, abstractmethod

from torch import Tensor, nn

from d2nn.contracts import OutputBundle, Sample


class Metric(nn.Module, ABC):
    @abstractmethod
    def forward(self, sample: Sample, outputs: OutputBundle) -> Tensor:
        """Compute a detached scalar metric without changing optimization state."""
