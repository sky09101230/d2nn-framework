"""Stable semantic and component contracts for project-owned research code."""

from d2nn.contracts.artifact import ArtifactRecord
from d2nn.contracts.component import (
    Component,
    Encoder,
    Modulator,
    OpticalOperator,
    Propagation,
    Readout,
)
from d2nn.contracts.field import Field
from d2nn.contracts.metric import Metric, MetricRecord
from d2nn.contracts.objective import Objective
from d2nn.contracts.output import LossBundle, OutputBundle
from d2nn.contracts.sample import Batch, Sample
from d2nn.contracts.training import RecipeResult, TrainingRecipe

__all__ = [
    "ArtifactRecord",
    "Batch",
    "Component",
    "Encoder",
    "Field",
    "LossBundle",
    "Metric",
    "MetricRecord",
    "Modulator",
    "Objective",
    "OpticalOperator",
    "OutputBundle",
    "Propagation",
    "Readout",
    "RecipeResult",
    "Sample",
    "TrainingRecipe",
]
