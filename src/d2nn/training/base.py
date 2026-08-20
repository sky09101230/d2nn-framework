"""Training recipe contract."""

from __future__ import annotations

from abc import ABC, abstractmethod

from torch.optim import Optimizer

from d2nn.contracts import Sample, TrainingStepResult
from d2nn.models import TaskModel


class TrainingRecipe(ABC):
    @abstractmethod
    def step(self, model: TaskModel, sample: Sample, optimizer: Optimizer) -> TrainingStepResult:
        """Execute the recipe's parameter-update protocol for one sample batch."""
