from __future__ import annotations

import math
from datetime import datetime, timedelta

import pytest
import torch

from d2nn import ArtifactRecord, Batch, Field, LossBundle, MetricRecord, OutputBundle, Sample
from tests.dummies import DatasetLevelMetric


def test_sample_and_batch_are_task_neutral() -> None:
    sample = Sample(input={"anything": 1}, target="label", metadata={"source": "dummy"})
    batch = Batch((sample,))
    assert batch.samples[0].input == {"anything": 1}


def test_batch_rejects_empty_or_non_sample_items() -> None:
    with pytest.raises(ValueError):
        Batch(())
    with pytest.raises(TypeError):
        Batch((object(),))  # type: ignore[arg-type]


def test_field_semantics_and_autograd() -> None:
    real = torch.ones((1, 1, 2, 2), requires_grad=True)
    field = Field(torch.complex(real, torch.zeros_like(real)), 1.0, (2.0, 3.0))
    assert field.shape == torch.Size((1, 1, 2, 2))
    assert torch.allclose(field.amplitude, torch.ones_like(real))
    assert torch.allclose(field.intensity, torch.ones_like(real))
    assert torch.allclose(field.intensity_sum(), torch.tensor([[4.0]]))
    assert torch.allclose(field.area_integrated_intensity(), torch.tensor([[24.0]]))
    field.area_integrated_intensity().sum().backward()
    assert real.grad is not None


def test_metric_extension_point_allows_dataset_level_lifecycle() -> None:
    metric = DatasetLevelMetric()
    metric.update(1.0)
    metric.update(3.0)
    assert metric.finalize() == 2.0
    assert not hasattr(metric, "compute")


@pytest.mark.parametrize(
    "data,wavelength,spacing,error",
    [
        (torch.ones(2, 2), 1.0, (1.0, 1.0), ValueError),
        (torch.ones(1, 1, 2, 2), 1.0, (1.0, 1.0), TypeError),
        (torch.ones(1, 1, 2, 2, dtype=torch.complex64), 0.0, (1.0, 1.0), ValueError),
    ],
)
def test_field_validation(
    data: torch.Tensor, wavelength: float, spacing: tuple[float, float], error: type[Exception]
) -> None:
    with pytest.raises(error):
        Field(data, wavelength, spacing)


def test_output_and_loss_bundles_remain_open() -> None:
    output = OutputBundle(values={"project_value": {"nested": True}})
    loss = torch.tensor(2.0, requires_grad=True)
    bundle = LossBundle(loss, {"project_component": loss / 2})
    assert output.values["project_value"] == {"nested": True}
    assert bundle.detached() == {"project_component": 1.0, "total": 2.0}


def test_metric_record_accepts_arbitrary_names_and_round_trips() -> None:
    record = MetricRecord(
        "custom_coherence_score", 0.25, step=3, epoch=1, split="validation", metadata={"k": 2}
    )
    assert MetricRecord.from_dict(record.to_dict()) == record
    assert datetime.fromisoformat(record.timestamp).utcoffset() == timedelta(0)
    with pytest.raises(ValueError):
        MetricRecord("bad", math.inf, step=0)


def test_artifact_record_accepts_arbitrary_kind_and_round_trips() -> None:
    record = ArtifactRecord(
        name="wavefront", kind="project_defined_kind", path="files/value.bin", metadata={"v": 1}
    )
    assert ArtifactRecord.from_dict(record.to_dict()) == record
    assert datetime.fromisoformat(record.timestamp).utcoffset() == timedelta(0)
