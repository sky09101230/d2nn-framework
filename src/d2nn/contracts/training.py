"""Training lifecycle contracts without update-algorithm assumptions."""

from __future__ import annotations

import dataclasses
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from d2nn.runtime.engine import RuntimeContext


@dataclass(slots=True)
class RecipeResult:
    """Generic recipe result consumed by the neutral Engine."""

    summary: dict[str, Any] = dataclasses.field(default_factory=dict)
    state: dict[str, Any] = dataclasses.field(default_factory=dict)


class TrainingRecipe(ABC):
    @abstractmethod
    def execute(self, context: RuntimeContext) -> RecipeResult:
        """Own every scientific stage, update, freeze, and alternation decision."""
