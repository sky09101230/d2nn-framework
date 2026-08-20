"""Execution lifecycle that delegates all scientific updates to a recipe."""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import Any, Protocol

from d2nn.contracts import RecipeResult, TrainingRecipe
from d2nn.runtime.hooks import Hook, call_hooks


class RunLifecycle(Protocol):
    def start(self) -> None: ...

    def complete(self, summary: dict[str, Any]) -> None: ...

    def fail(self, error: BaseException | str) -> None: ...


@dataclass(slots=True)
class RuntimeContext:
    run: RunLifecycle
    components: dict[str, Any] = dataclasses.field(default_factory=dict)
    optimizers: dict[str, Any] = dataclasses.field(default_factory=dict)
    schedulers: dict[str, Any] = dataclasses.field(default_factory=dict)
    state: dict[str, Any] = dataclasses.field(default_factory=dict)


class Engine:
    def __init__(self, hooks: tuple[Hook, ...] = ()) -> None:
        self.hooks = hooks

    def execute(self, recipe: TrainingRecipe, context: RuntimeContext) -> RecipeResult:
        call_hooks(self.hooks, "before_run", context)
        context.run.start()
        try:
            result = recipe.execute(context)
            if not isinstance(result, RecipeResult):
                raise TypeError("TrainingRecipe.execute must return RecipeResult")
            context.run.complete(result.summary)
            call_hooks(self.hooks, "after_run", context, result)
            return result
        except BaseException as exc:
            context.run.fail(exc)
            call_hooks(self.hooks, "on_error", context, exc)
            raise
