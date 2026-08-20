"""Objective contract."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any

from torch import nn

from d2nn.contracts import LossBundle, OutputBundle, Sample


class Objective(nn.Module, ABC):
    @abstractmethod
    def forward(
        self,
        sample: Sample,
        outputs: OutputBundle,
        context: Mapping[str, Any] | None = None,
    ) -> LossBundle:
        """Return a differentiable total and named component losses."""
