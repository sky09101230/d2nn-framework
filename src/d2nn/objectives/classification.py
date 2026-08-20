"""Classification objectives."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import torch
from torch import nn

from d2nn.contracts import LossBundle, OutputBundle, Sample
from d2nn.objectives.base import Objective


class ClassificationObjective(Objective):
    def __init__(self, power_weight: float = 0.0) -> None:
        super().__init__()
        if power_weight < 0:
            raise ValueError("power_weight must be non-negative")
        self.power_weight = float(power_weight)
        self.task_loss = nn.CrossEntropyLoss()

    def forward(
        self,
        sample: Sample,
        outputs: OutputBundle,
        context: Mapping[str, Any] | None = None,
    ) -> LossBundle:
        del context
        if sample.target is None:
            raise ValueError("classification objective requires Sample.target")
        if outputs.prediction is None:
            raise ValueError("classification objective requires OutputBundle.prediction")
        task = self.task_loss(outputs.prediction, sample.target.long())
        components = {"task": task}
        total = task
        if self.power_weight:
            if outputs.field is None:
                raise ValueError("power regularization requires OutputBundle.field")
            power = outputs.field.power().mean()
            components["power"] = power
            total = total + self.power_weight * power
        if not torch.isfinite(total):
            raise ValueError("objective produced a non-finite total loss")
        return LossBundle(total=total, components=components)
