from __future__ import annotations

import pytest
import torch

from d2nn import Field


def make_field(*, requires_grad: bool = False) -> Field:
    real = torch.tensor([[[[3.0, 0.0], [1.0, -2.0]]]], requires_grad=requires_grad)
    imag = torch.tensor([[[[4.0, 1.0], [0.0, 2.0]]]], requires_grad=requires_grad)
    return Field(torch.complex(real, imag), wavelength=532e-9, spacing=(8e-6, 10e-6))


@pytest.mark.parametrize(
    "data,error",
    [
        (torch.ones(1, 1, 2, 2), TypeError),
        (torch.ones(1, 2, 2, dtype=torch.complex64), ValueError),
        (torch.ones(1, 1, 0, 2, dtype=torch.complex64), ValueError),
    ],
)
def test_field_rejects_invalid_data(data: torch.Tensor, error: type[Exception]) -> None:
    with pytest.raises(error):
        Field(data, wavelength=532e-9, spacing=(8e-6, 8e-6))


@pytest.mark.parametrize(
    ("wavelength", "spacing"),
    [(0.0, (1.0, 1.0)), (float("nan"), (1.0, 1.0)), (1.0, (-1.0, 1.0))],
)
def test_field_rejects_invalid_metadata(wavelength: float, spacing: tuple[float, float]) -> None:
    with pytest.raises(ValueError):
        Field(torch.ones(1, 1, 2, 2, dtype=torch.complex64), wavelength, spacing)


def test_field_derived_quantities_and_power() -> None:
    field = make_field()
    torch.testing.assert_close(field.amplitude, field.data.abs())
    torch.testing.assert_close(field.phase, torch.angle(field.data))
    torch.testing.assert_close(field.intensity, field.data.abs().square())
    torch.testing.assert_close(field.power(), field.intensity.sum(dim=(-2, -1)))
    assert field.power().shape == (1, 1)


def test_field_to_preserves_metadata_and_autograd() -> None:
    field = make_field(requires_grad=True)
    moved = field.to(dtype=torch.complex128)
    assert moved.dtype == torch.complex128
    assert moved.wavelength == field.wavelength
    assert moved.spacing == field.spacing
    moved.intensity.sum().backward()
    assert field.data.grad_fn is not None


def test_field_to_rejects_real_dtype() -> None:
    with pytest.raises(TypeError):
        make_field().to(dtype=torch.float32)
