"""Execution shell for a training recipe."""

from __future__ import annotations

from torch.optim import Optimizer

from d2nn.contracts import Sample, TrainingStepResult
from d2nn.models import TaskModel
from d2nn.training.base import TrainingRecipe


class Trainer:
    def __init__(self, model: TaskModel, recipe: TrainingRecipe, optimizer: Optimizer) -> None:
        self.model = model
        self.recipe = recipe
        self.optimizer = optimizer

    def train_step(self, sample: Sample) -> TrainingStepResult:
        return self.recipe.step(self.model, sample, self.optimizer)
