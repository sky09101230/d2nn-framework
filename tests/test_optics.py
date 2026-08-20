from __future__ import annotations

import pytest
import torch

from d2nn import (
    AngularSpectrumPropagation,
    Field,
    OpticalOperator,
    OpticalSystem,
    PhaseOnlyModulator,
)


def plane_wave(*, requires_grad: bool = False, size: int = 8) -> Field:
    real = torch.ones(1, 1, size, size, requires_grad=requires_grad)
    imag = torch.zeros_like(real, requires_grad=requires_grad)
    return Field(torch.complex(real, imag), 532e-9, (8e-6, 8e-6))


def test_asm_zero_distance_is_identity_and_differentiable() -> None:
    field = plane_wave(requires_grad=True)
    output = AngularSpectrumPropagation(distance=0.0)(field)
    torch.testing.assert_close(output.data, field.data)
    assert output.spacing == field.spacing
    output.intensity.sum().backward()
    assert field.data.grad_fn is not None


def test_asm_rejects_non_scalar_field() -> None:
    field = Field(torch.ones(1, 2, 8, 8, dtype=torch.complex64), 532e-9, (8e-6, 8e-6))
    with pytest.raises(ValueError, match="C=1"):
        AngularSpectrumPropagation(0.1)(field)


def test_phase_only_zero_mask_is_identity_and_serializable() -> None:
    field = plane_wave()
    modulator = PhaseOnlyModulator((8, 8), trainable=True)
    output = modulator(field)
    torch.testing.assert_close(output.data, field.data)
    assert "phase" in modulator.state_dict()
    output.intensity.sum().backward()
    assert modulator.phase.grad is not None


def test_phase_only_fixed_mask_is_unit_magnitude() -> None:
    modulator = PhaseOnlyModulator((8, 8), initial_phase=0.7, trainable=False)
    transmission = torch.polar(torch.ones_like(modulator.phase), modulator.phase)
    torch.testing.assert_close(transmission.abs(), torch.ones_like(modulator.phase))
    assert not list(modulator.parameters())


def test_phase_only_rejects_mismatched_shape() -> None:
    with pytest.raises(ValueError, match="does not match"):
        PhaseOnlyModulator((4, 4))(plane_wave(size=8))


class Multiply(OpticalOperator):
    trace_name = "multiply"

    def __init__(self, factor: float) -> None:
        super().__init__()
        self.factor = factor

    def forward(self, field: Field) -> Field:
        self.validate_field(field)
        return Field(field.data * self.factor, field.wavelength, field.spacing)


def test_optical_system_order_and_trace() -> None:
    field = plane_wave()
    system = OpticalSystem([Multiply(2.0), Multiply(3.0)])
    output = system(field)
    assert isinstance(output, Field)
    torch.testing.assert_close(output.data, field.data * 6.0)

    traced, trace = system(field, return_trace=True)
    torch.testing.assert_close(traced.data, output.data)
    assert list(trace) == ["input", "00_multiply", "01_multiply", "output"]
    assert not hasattr(system, "trace")


def test_optical_system_rejects_empty_or_non_operator() -> None:
    with pytest.raises(ValueError):
        OpticalSystem([])
    with pytest.raises(TypeError):
        OpticalSystem([torch.nn.Identity()])  # type: ignore[list-item]
