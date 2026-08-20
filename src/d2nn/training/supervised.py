"""Single-stage supervised training recipe."""

from __future__ import annotations

from collections.abc import Mapping

from torch.optim import Optimizer

from d2nn.contracts import Sample, TrainingStepResult
from d2nn.metrics import Metric
from d2nn.models import TaskModel
from d2nn.objectives import Objective
from d2nn.training.base import TrainingRecipe


class SupervisedRecipe(TrainingRecipe):
    def __init__(self, objective: Objective, metrics: Mapping[str, Metric] | None = None) -> None:
        self.objective = objective
        self.metrics = dict(metrics or {})

    def step(self, model: TaskModel, sample: Sample, optimizer: Optimizer) -> TrainingStepResult:
        model.train()
        optimizer.zero_grad(set_to_none=True)
        outputs = model(sample)
        losses = self.objective(sample, outputs, context={"training": True})
        losses.total.backward()
        optimizer.step()
        metric_values = {name: metric(sample, outputs) for name, metric in self.metrics.items()}
        return TrainingStepResult(outputs=outputs, losses=losses, metrics=metric_values)
