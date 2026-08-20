"""Managed artifact payloads with open project-defined kinds."""

from __future__ import annotations

import shutil
from pathlib import Path

from d2nn.contracts import ArtifactRecord
from d2nn.experiment._io import append_jsonl, read_jsonl, safe_filename


class ArtifactStore:
    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory).resolve()
        self.files_directory = self.directory / "files"
        self.files_directory.mkdir(parents=True, exist_ok=True)
        self.index_path = self.directory / "records.jsonl"

    def path(self, filename: str) -> Path:
        return self.files_directory / safe_filename(filename)

    def register(
        self,
        path: str | Path,
        *,
        name: str,
        kind: str,
        step: int | None = None,
        split: str | None = None,
        producer: str | None = None,
        metadata: dict[str, object] | None = None,
        copy: bool = False,
    ) -> ArtifactRecord:
        source = Path(path).resolve()
        if not source.is_file():
            raise FileNotFoundError(source)
        if copy:
            destination = self.path(source.name)
            if destination.exists():
                raise FileExistsError(destination)
            shutil.copy2(source, destination)
            source = destination
        try:
            relative = source.relative_to(self.directory)
        except ValueError as exc:
            raise ValueError(
                "artifact must be managed by this store or registered with copy=True"
            ) from exc
        record = ArtifactRecord(
            name=name,
            kind=kind,
            path=relative.as_posix(),
            step=step,
            split=split,
            producer=producer,
            metadata=dict(metadata or {}),
        )
        append_jsonl(self.index_path, record.to_dict())
        return record

    def load(self) -> tuple[ArtifactRecord, ...]:
        return tuple(ArtifactRecord.from_dict(value) for value in read_jsonl(self.index_path))

    def resolve(self, record: ArtifactRecord) -> Path:
        candidate = (self.directory / record.path).resolve()
        try:
            candidate.relative_to(self.directory)
        except ValueError as exc:
            raise ValueError("artifact record escapes its managed directory") from exc
        return candidate
