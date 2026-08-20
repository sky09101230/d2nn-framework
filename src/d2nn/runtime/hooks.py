"""Neutral runtime hook lifecycle."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from d2nn.contracts import RecipeResult
    from d2nn.runtime.engine import RuntimeContext


class Hook:
    """Override only the lifecycle notifications a project needs."""

    def before_run(self, context: RuntimeContext) -> None:
        pass

    def after_run(self, context: RuntimeContext, result: RecipeResult) -> None:
        pass

    def on_error(self, context: RuntimeContext, error: BaseException) -> None:
        pass


def call_hooks(hooks: tuple[Hook, ...], method: str, *args: Any) -> None:
    for hook in hooks:
        getattr(hook, method)(*args)
