"""Task-level composition around an optical system."""

from __future__ import annotations

from torch import nn

from d2nn.contracts import OutputBundle, Sample
from d2nn.encoders import Encoder
from d2nn.fields import Field
from d2nn.optics import OpticalSystem
from d2nn.readouts import Readout


class TaskModel(nn.Module):
    def __init__(self, encoder: Encoder, optical_system: OpticalSystem, readout: Readout) -> None:
        super().__init__()
        self.encoder = encoder
        self.optical_system = optical_system
        self.readout = readout

    def forward(self, sample: Sample, *, return_trace: bool = False) -> OutputBundle:
        encoded = self.encoder(sample)
        if return_trace:
            output_field, trace = self.optical_system(encoded, return_trace=True)
            outputs = self.readout(output_field)
            outputs.aux["trace"] = trace
            return outputs
        output_field = self.optical_system(encoded)
        if not isinstance(output_field, Field):
            raise TypeError("OpticalSystem default forward must return a Field")
        return self.readout(output_field)
