"""Region-energy detector readouts."""

from __future__ import annotations

from collections.abc import Sequence

import torch

from d2nn.contracts import OutputBundle
from d2nn.fields import Field
from d2nn.readouts.base import Readout

Region = tuple[float, float, float, float]


class RegionDetector(Readout):
    """Measure optical energy in normalized rectangular detector regions."""

    def __init__(
        self, regions: Sequence[Sequence[float]] | None = None, eps: float = 1e-12
    ) -> None:
        super().__init__()
        configured = regions if regions is not None else _ten_region_grid()
        self.regions = tuple(_validate_region(region) for region in configured)
        if not self.regions:
            raise ValueError("RegionDetector requires at least one region")
        if eps <= 0:
            raise ValueError("eps must be positive")
        self.eps = float(eps)

    def forward(self, field: Field) -> OutputBundle:
        if field.shape[1] != 1:
            raise ValueError("RegionDetector v0.1 supports only scalar fields with C=1")
        height, width = field.shape[-2:]
        intensity = field.intensity.sum(dim=1)
        measurements = []
        pixel_regions: list[tuple[int, int, int, int]] = []
        for y0, y1, x0, x1 in self.regions:
            top = min(int(y0 * height), height - 1)
            bottom = max(top + 1, min(int(round(y1 * height)), height))
            left = min(int(x0 * width), width - 1)
            right = max(left + 1, min(int(round(x1 * width)), width))
            measurements.append(intensity[:, top:bottom, left:right].sum(dim=(-2, -1)))
            pixel_regions.append((top, bottom, left, right))
        measurement = torch.stack(measurements, dim=-1)
        prediction = torch.log(measurement + self.eps)
        return OutputBundle(
            prediction=prediction,
            measurement=measurement,
            field=field,
            aux={"pixel_regions": pixel_regions},
        )


def _validate_region(region: Sequence[float]) -> Region:
    if len(region) != 4:
        raise ValueError("each region must be (y0, y1, x0, x1)")
    y0, y1, x0, x1 = (float(value) for value in region)
    if not (0 <= y0 < y1 <= 1 and 0 <= x0 < x1 <= 1):
        raise ValueError("region bounds must be ordered values within [0, 1]")
    return y0, y1, x0, x1


def _ten_region_grid() -> tuple[Region, ...]:
    return tuple(
        (row / 2, (row + 1) / 2, column / 5, (column + 1) / 5)
        for row in range(2)
        for column in range(5)
    )
