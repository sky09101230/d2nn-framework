"""Public API for the D2NN research framework."""

from d2nn.contracts import LossBundle, OutputBundle, Sample, TrainingStepResult
from d2nn.encoders import AmplitudeEncoder, Encoder
from d2nn.experiment import CheckpointMismatchError, Run
from d2nn.fields import Field
from d2nn.metrics import Accuracy, Metric
from d2nn.models import TaskModel
from d2nn.objectives import ClassificationObjective, Objective
from d2nn.optics import (
    AngularSpectrumPropagation,
    OpticalOperator,
    OpticalSystem,
    PhaseOnlyModulator,
)
from d2nn.readouts import Readout, RegionDetector
from d2nn.training import SupervisedRecipe, Trainer, TrainingRecipe

__version__ = "0.1.0"

__all__ = [
    "Accuracy",
    "AmplitudeEncoder",
    "AngularSpectrumPropagation",
    "ClassificationObjective",
    "CheckpointMismatchError",
    "Encoder",
    "Field",
    "LossBundle",
    "Metric",
    "Objective",
    "OpticalOperator",
    "OpticalSystem",
    "OutputBundle",
    "PhaseOnlyModulator",
    "Readout",
    "RegionDetector",
    "Run",
    "Sample",
    "SupervisedRecipe",
    "TaskModel",
    "Trainer",
    "TrainingRecipe",
    "TrainingStepResult",
    "__version__",
]
