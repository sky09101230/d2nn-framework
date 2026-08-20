from __future__ import annotations

import torch

from d2nn import (
    Accuracy,
    AmplitudeEncoder,
    AngularSpectrumPropagation,
    ClassificationObjective,
    Field,
    OpticalOperator,
    OpticalSystem,
    OutputBundle,
    PhaseOnlyModulator,
    Readout,
    RegionDetector,
    Sample,
    SupervisedRecipe,
    TaskModel,
    Trainer,
)


def make_sample(batch: int = 3, size: int = 10) -> Sample:
    values = torch.rand(batch, size, size)
    targets = torch.arange(batch) % 10
    return Sample(values, targets, metadata={"source": "in-memory"})


def make_model(mapping: str = "sqrt_intensity") -> TaskModel:
    encoder = AmplitudeEncoder(532e-9, (8e-6, 8e-6), mapping=mapping)  # type: ignore[arg-type]
    system = OpticalSystem(
        [
            AngularSpectrumPropagation(0.0),
            PhaseOnlyModulator((10, 10)),
            AngularSpectrumPropagation(0.02),
        ]
    )
    return TaskModel(encoder, system, RegionDetector())


def test_sample_reuses_data_with_explicit_encoder_mapping() -> None:
    sample = Sample(torch.full((2, 4, 4), 0.25))
    amplitude = AmplitudeEncoder(532e-9, (1e-6, 1e-6), mapping="amplitude")(sample)
    intensity = AmplitudeEncoder(532e-9, (1e-6, 1e-6), mapping="sqrt_intensity")(sample)
    torch.testing.assert_close(amplitude.amplitude, torch.full((2, 1, 4, 4), 0.25))
    torch.testing.assert_close(intensity.amplitude, torch.full((2, 1, 4, 4), 0.5))
    assert torch.all(sample.input == 0.25)


def test_region_readout_returns_structured_output() -> None:
    output = make_model()(make_sample())
    assert output.prediction is not None and output.prediction.shape == (3, 10)
    assert output.measurement is not None and output.measurement.shape == (3, 10)
    assert output.field is not None
    assert len(output.aux["pixel_regions"]) == 10


def test_objective_metric_and_training_recipe_update_parameters() -> None:
    model = make_model()
    sample = make_sample()
    objective = ClassificationObjective(power_weight=1e-4)
    metric = Accuracy()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-2)
    trainer = Trainer(model, SupervisedRecipe(objective, {"accuracy": metric}), optimizer)
    before = model.optical_system.operators[1].phase.detach().clone()
    result = trainer.train_step(sample)
    after = model.optical_system.operators[1].phase.detach()
    assert torch.isfinite(result.losses.total)
    assert set(result.losses.components) == {"task", "power"}
    assert set(result.metrics) == {"accuracy"}
    assert not torch.equal(before, after)
    assert result.metrics["accuracy"].grad_fn is None


class IdentityOperator(OpticalOperator):
    def forward(self, field: Field) -> Field:
        return field


class MeanReadout(Readout):
    def forward(self, field: Field) -> OutputBundle:
        measurement = field.intensity.mean(dim=(-2, -1))
        prediction = measurement.repeat(1, 10)
        return OutputBundle(prediction=prediction, measurement=measurement, field=field)


def test_components_can_be_swapped_without_new_optical_system_class() -> None:
    sample = make_sample(batch=1, size=4)
    first = TaskModel(
        AmplitudeEncoder(532e-9, (1e-6, 1e-6), mapping="amplitude"),
        OpticalSystem([IdentityOperator()]),
        MeanReadout(),
    )
    second = TaskModel(
        AmplitudeEncoder(532e-9, (1e-6, 1e-6), mapping="sqrt_intensity"),
        OpticalSystem([AngularSpectrumPropagation(0.0)]),
        RegionDetector(),
    )
    assert first(sample).prediction is not None
    assert second(sample).prediction is not None
    assert type(first.optical_system) is type(second.optical_system)


def test_trace_is_available_through_task_model_only_when_requested() -> None:
    model = make_model()
    normal = model(make_sample(batch=1))
    traced = model(make_sample(batch=1), return_trace=True)
    assert "trace" not in normal.aux
    assert list(traced.aux["trace"])[0] == "input"
