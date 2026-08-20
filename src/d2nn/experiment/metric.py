"""Append-only metric persistence."""

from __future__ import annotations

from pathlib import Path

from d2nn.contracts import MetricRecord
from d2nn.experiment._io import append_jsonl, read_jsonl


class MetricCollection:
    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.index_path = self.directory / "records.jsonl"

    def append(self, record: MetricRecord) -> None:
        if not isinstance(record, MetricRecord):
            raise TypeError("MetricCollection accepts MetricRecord instances")
        append_jsonl(self.index_path, record.to_dict())

    def load(self) -> tuple[MetricRecord, ...]:
        return tuple(MetricRecord.from_dict(value) for value in read_jsonl(self.index_path))

    def names(self) -> tuple[str, ...]:
        return tuple(sorted({record.name for record in self.load()}))

    def history(self, name: str) -> tuple[MetricRecord, ...]:
        if not name:
            raise ValueError("metric name must be non-empty")
        return tuple(record for record in self.load() if record.name == name)
