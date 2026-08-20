"""Optional generic composition of encoder, optical system, and readout."""

from __future__ import annotations

from torch import nn

from d2nn.contracts import Encoder, Field, OutputBundle, Readout, Sample
from d2nn.runtime.optical_system import OpticalSystem


class TaskModel(nn.Module):
    """A convenience composition, not an Experiment or training protocol."""

    def __init__(self, encoder: Encoder, optical_system: OpticalSystem, readout: Readout) -> None:
        super().__init__()
        self.encoder = encoder
        self.optical_system = optical_system
        self.readout = readout

    def forward(self, sample: Sample, *, return_trace: bool = False) -> OutputBundle:
        encoded = self.encoder(sample)
        if not isinstance(encoded, Field):
            raise TypeError("Encoder must return a Field")
        if return_trace:
            output_field, trace = self.optical_system(encoded, return_trace=True)
            outputs = self.readout(output_field)
            outputs.metadata["trace"] = trace
            return outputs
        output_field = self.optical_system(encoded)
        if not isinstance(output_field, Field):
            raise TypeError("OpticalSystem default forward must return a Field")
        return self.readout(output_field)
