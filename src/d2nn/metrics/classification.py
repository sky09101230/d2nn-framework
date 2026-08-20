"""Classification metrics."""

from __future__ import annotations

import torch
from torch import Tensor

from d2nn.contracts import OutputBundle, Sample
from d2nn.metrics.base import Metric


class Accuracy(Metric):
    def forward(self, sample: Sample, outputs: OutputBundle) -> Tensor:
        if sample.target is None or outputs.prediction is None:
            raise ValueError("accuracy requires targets and predictions")
        with torch.no_grad():
            return (outputs.prediction.argmax(dim=-1) == sample.target).float().mean().detach()
