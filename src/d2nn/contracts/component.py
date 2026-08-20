"""Scientific component interfaces owned by projects and composed by the framework."""

from __future__ import annotations

from abc import ABC, abstractmethod

from torch import nn

from d2nn.contracts.field import Field
from d2nn.contracts.output import OutputBundle
from d2nn.contracts.sample import Sample


class Component(nn.Module, ABC):
    """Base for trainable or stateless project components."""

    @property
    def trace_name(self) -> str:
        return self.__class__.__name__


class Encoder(Component):
    @abstractmethod
    def forward(self, sample: Sample) -> Field:
        """Interpret a project sample as an optical field."""


class OpticalOperator(Component):
    @abstractmethod
    def forward(self, field: Field) -> Field:
        """Transform one field into another while preserving explicit semantics."""


class Propagation(OpticalOperator, ABC):
    """Marker contract for project-owned propagation algorithms."""


class Modulator(OpticalOperator, ABC):
    """Marker contract for project-owned modulation mechanisms."""


class Readout(Component):
    @abstractmethod
    def forward(self, field: Field) -> OutputBundle:
        """Interpret an output field for a project-defined task."""
