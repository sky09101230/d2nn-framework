"""Optional torchvision-backed MNIST dataset configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Any


class MNISTData:
    """A lazy MNIST data source; torchvision is imported only when a loader is requested."""

    def __init__(
        self,
        root: str | Path = "data",
        batch_size: int = 64,
        download: bool = False,
        num_workers: int = 0,
    ) -> None:
        if batch_size <= 0 or num_workers < 0:
            raise ValueError("batch_size must be positive and num_workers non-negative")
        self.root = Path(root)
        self.batch_size = int(batch_size)
        self.download = bool(download)
        self.num_workers = int(num_workers)

    def make_loader(self, *, train: bool, shuffle: bool | None = None) -> Any:
        try:
            from torch.utils.data import DataLoader
            from torchvision import datasets, transforms  # type: ignore[import-untyped]
        except ImportError as exc:
            raise RuntimeError(
                "MNIST loading requires the optional 'd2nn-framework[mnist]' dependency"
            ) from exc
        dataset = datasets.MNIST(
            root=self.root,
            train=train,
            download=self.download,
            transform=transforms.ToTensor(),
        )
        return DataLoader(
            dataset,
            batch_size=self.batch_size,
            shuffle=train if shuffle is None else shuffle,
            num_workers=self.num_workers,
        )
