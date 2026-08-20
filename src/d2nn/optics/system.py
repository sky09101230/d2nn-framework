"""Ordered optical-system composition."""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Iterable

from torch import nn

from d2nn.fields import Field
from d2nn.optics.base import OpticalOperator


class OpticalSystem(nn.Module):
    """Compose optical operators in an explicit declared order."""

    def __init__(self, operators: Iterable[OpticalOperator]) -> None:
        super().__init__()
        items = list(operators)
        if not items:
            raise ValueError("OpticalSystem requires at least one operator")
        if not all(isinstance(item, OpticalOperator) for item in items):
            raise TypeError("OpticalSystem accepts only OpticalOperator instances")
        self.operators = nn.ModuleList(items)

    def forward(
        self, field: Field, *, return_trace: bool = False
    ) -> Field | tuple[Field, OrderedDict[str, Field]]:
        if not return_trace:
            current = field
            for operator in self.operators:
                current = operator(current)
            return current

        trace: OrderedDict[str, Field] = OrderedDict(input=field)
        current = field
        for index, operator in enumerate(self.operators):
            current = operator(current)
            name = f"{index:02d}_{operator.trace_name}"
            trace[name] = current
        trace["output"] = current
        return current, trace
