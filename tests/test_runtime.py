from __future__ import annotations

import pytest
import torch

from d2nn import (
    Engine,
    Field,
    OpticalSystem,
    RegistryError,
    RegistrySet,
    RuntimeContext,
    Sample,
    TaskModel,
)
from tests.dummies import (
    BiasModulator,
    DummyEncoder,
    DummyReadout,
    DummyRecipe,
    FailingRecipe,
    RecordingHook,
    RecordingRun,
    ScalePropagation,
)


def _field(value: float = 1.0) -> Field:
    data = torch.full((1, 1, 2, 2), complex(value), dtype=torch.complex64)
    return Field(data, 1.0, (1.0, 1.0))


def test_optical_system_executes_arbitrary_declared_order() -> None:
    first = OpticalSystem((ScalePropagation(2.0), BiasModulator(1.0)))
    second = OpticalSystem((BiasModulator(1.0), ScalePropagation(2.0)))
    assert torch.allclose(first(_field()).data, torch.full((1, 1, 2, 2), 3 + 0j))
    assert torch.allclose(second(_field()).data, torch.full((1, 1, 2, 2), 4 + 0j))


def test_optical_system_trace_is_opt_in() -> None:
    system = OpticalSystem((ScalePropagation(2.0), BiasModulator(1.0)))
    assert isinstance(system(_field()), Field)
    output, trace = system(_field(), return_trace=True)
    assert list(trace) == ["input", "00_ScalePropagation", "01_BiasModulator", "output"]
    assert trace["output"] is output


def test_task_model_is_optional_generic_composition() -> None:
    model = TaskModel(DummyEncoder(), OpticalSystem((ScalePropagation(2.0),)), DummyReadout())
    output = model(Sample(torch.ones(2, 2)))
    assert output.field is not None
    assert torch.allclose(output.values["mean_intensity"], torch.tensor([[4.0]]))


def test_registry_is_project_owned_and_source_aware() -> None:
    registries = RegistrySet(("optical_operator",))
    registry = registries["optical_operator"]
    registry.register("scale", ScalePropagation, source="tests.dummies")
    created = registry.create("scale", {"factor": 3.0})
    assert isinstance(created, ScalePropagation)
    assert registry.registration("scale").source == "tests.dummies"
    assert registries.resolution_manifest()["optical_operator"] == {
        "path": "optical_operator",
        "category": "optical_operator",
        "registry_name": "scale",
        "source": "tests.dummies",
        "module": "tests.dummies",
        "class_name": "ScalePropagation",
        "qualname": "ScalePropagation",
    }
    with pytest.raises(RegistryError, match="duplicate"):
        registry.register("scale", ScalePropagation)
    with pytest.raises(RegistryError, match="available: scale"):
        registry.create("missing")


def test_registry_set_has_no_framework_scientific_defaults() -> None:
    registries = RegistrySet()
    assert registries.categories() == ()
    assert registries.ensure("project_category") is registries["project_category"]


def test_engine_supports_named_optimizer_and_scheduler_collections() -> None:
    run = RecordingRun()
    hook = RecordingHook()
    context = RuntimeContext(
        run=run,
        components={"model": object()},
        optimizers={"first": object(), "second": object()},
        schedulers={"schedule": object()},
    )
    result = Engine((hook,)).execute(DummyRecipe(), context)
    assert run.events == ["start", "complete"]
    assert hook.events == ["before", "after"]
    assert result.state["optimizer_order"] == ["first", "second"]
    assert result.state["scheduler_order"] == ["schedule"]


def test_engine_marks_recipe_failure_and_notifies_hooks() -> None:
    run = RecordingRun()
    hook = RecordingHook()
    with pytest.raises(RuntimeError, match="dummy failure"):
        Engine((hook,)).execute(FailingRecipe(), RuntimeContext(run=run))
    assert run.events == ["start", "fail"]
    assert hook.events == ["before", "error"]
