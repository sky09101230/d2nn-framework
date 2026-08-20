"""Side-effect-free evaluation metrics."""

from d2nn.metrics.base import Metric
from d2nn.metrics.classification import Accuracy

__all__ = ["Accuracy", "Metric"]
