"""Project-owned objective contract."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any

from torch import nn

from d2nn.contracts.output import LossBundle, OutputBundle
from d2nn.contracts.sample import Sample


class Objective(nn.Module, ABC):
    @abstractmethod
    def forward(
        self,
        sample: Sample,
        outputs: OutputBundle,
        *,
        context: Mapping[str, Any] | None = None,
    ) -> LossBundle:
        """Return project-defined differentiable losses."""
