"""Ordered composition for arbitrary project-owned optical operators."""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Iterable

from torch import nn

from d2nn.contracts import Field, OpticalOperator


class OpticalSystem(nn.Module):
    """Execute optical operators in their explicitly declared order."""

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
        if not isinstance(field, Field):
            raise TypeError("OpticalSystem input must be a Field")
        current = field
        if not return_trace:
            for operator in self.operators:
                current = operator(current)
                if not isinstance(current, Field):
                    raise TypeError("OpticalOperator must return a Field")
            return current

        trace: OrderedDict[str, Field] = OrderedDict(input=field)
        for index, operator in enumerate(self.operators):
            current = operator(current)
            if not isinstance(current, Field):
                raise TypeError("OpticalOperator must return a Field")
            trace[f"{index:02d}_{operator.trace_name}"] = current
        trace["output"] = current
        return current, trace
