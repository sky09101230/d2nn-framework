"""Project-local dummy components used to test Framework contracts only."""

from __future__ import annotations

from typing import Any

import torch
from torch import Tensor

from d2nn import (
    ComponentSpec,
    Encoder,
    ExperimentSpec,
    Field,
    Hook,
    LossBundle,
    Metric,
    Modulator,
    Objective,
    OptimizerSpec,
    OutputBundle,
    Propagation,
    Readout,
    RecipeResult,
    RuntimeContext,
    Sample,
    SchedulerSpec,
    TrainingRecipe,
    TrainingSpec,
)


class DummyEncoder(Encoder):
    def __init__(self, wavelength: float = 1.0, spacing: tuple[float, float] = (1.0, 1.0)):
        super().__init__()
        self.wavelength = wavelength
        self.spacing = spacing

    def forward(self, sample: Sample) -> Field:
        if not isinstance(sample.input, Tensor):
            raise TypeError("dummy input must be a Tensor")
        value = sample.input
        if value.ndim == 2:
            value = value[None, None]
        if not value.is_complex():
            value = torch.complex(value.float(), torch.zeros_like(value.float()))
        return Field(value, self.wavelength, self.spacing)


class ScalePropagation(Propagation):
    def __init__(self, factor: float = 1.0):
        super().__init__()
        self.factor = factor

    def forward(self, field: Field) -> Field:
        return Field(field.data * self.factor, field.wavelength, field.spacing)


class BiasModulator(Modulator):
    def __init__(self, bias: float = 0.0):
        super().__init__()
        self.bias = bias

    def forward(self, field: Field) -> Field:
        return Field(field.data + self.bias, field.wavelength, field.spacing)


class DummyReadout(Readout):
    def forward(self, field: Field) -> OutputBundle:
        value = field.intensity.mean(dim=(-2, -1))
        return OutputBundle(primary=value, field=field, values={"mean_intensity": value})


class DummyObjective(Objective):
    def forward(
        self,
        sample: Sample,
        outputs: OutputBundle,
        *,
        context: dict[str, Any] | None = None,
    ) -> LossBundle:
        del sample, context
        assert isinstance(outputs.primary, Tensor)
        total = outputs.primary.mean()
        return LossBundle(total=total, components={"dummy": total})


class DummyMetric(Metric):
    def compute(self, sample: Sample, outputs: OutputBundle) -> float:
        del sample
        assert isinstance(outputs.primary, Tensor)
        return float(outputs.primary.detach().mean())


class DummyRecipe(TrainingRecipe):
    def execute(self, context: RuntimeContext) -> RecipeResult:
        context.state["optimizer_order"] = list(context.optimizers)
        context.state["scheduler_order"] = list(context.schedulers)
        return RecipeResult(summary={"executed": True}, state=dict(context.state))


class FailingRecipe(TrainingRecipe):
    def execute(self, context: RuntimeContext) -> RecipeResult:
        del context
        raise RuntimeError("dummy failure")


class RecordingRun:
    def __init__(self) -> None:
        self.events: list[str] = []
        self.summary: dict[str, Any] | None = None
        self.error: str | None = None

    def start(self) -> None:
        self.events.append("start")

    def complete(self, summary: dict[str, Any]) -> None:
        self.events.append("complete")
        self.summary = summary

    def fail(self, error: BaseException | str) -> None:
        self.events.append("fail")
        self.error = str(error)


class RecordingHook(Hook):
    def __init__(self) -> None:
        self.events: list[str] = []

    def before_run(self, context: RuntimeContext) -> None:
        del context
        self.events.append("before")

    def after_run(self, context: RuntimeContext, result: RecipeResult) -> None:
        del context, result
        self.events.append("after")

    def on_error(self, context: RuntimeContext, error: BaseException) -> None:
        del context, error
        self.events.append("error")


def component(category: str, type_name: str, **params: Any) -> ComponentSpec:
    return ComponentSpec(category=category, type=type_name, params=params)


def make_spec(
    *,
    execution: dict[str, Any] | None = None,
    operator_factor: float = 2.0,
    tags: tuple[str, ...] = ("baseline",),
) -> ExperimentSpec:
    optimizer = OptimizerSpec(name="first", type="dummy_optimizer", targets=("model",))
    scheduler = SchedulerSpec(
        name="schedule", type="dummy_scheduler", optimizer="first", params={"rate": 0.5}
    )
    return ExperimentSpec(
        metadata={"name": "dummy_experiment", "tags": list(tags)},
        data=component("data", "dummy_data"),
        encoder=component("encoder", "dummy_encoder"),
        optical_system=(
            component("optical_operator", "scale", factor=operator_factor),
            component("optical_operator", "bias", bias=1.0),
        ),
        readout=component("readout", "dummy_readout"),
        objective=component("objective", "dummy_objective"),
        metrics=(component("metric", "dummy_metric"),),
        training=TrainingSpec(
            recipe=component("recipe", "dummy_recipe"),
            optimizers=(optimizer,),
            schedulers=(scheduler,),
            duration={"steps": 3},
            stopping={"policy": "project_owned"},
        ),
        evaluation_policy={"interval": 1},
        artifact_policy={"keep": ["diagnostic"]},
        execution=dict(execution or {"seed": 1, "data_root": "data", "workers": 0}),
    )
