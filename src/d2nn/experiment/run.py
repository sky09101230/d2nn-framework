"""One persisted execution of an Experiment."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from d2nn.experiment._io import read_json, read_yaml, safe_filename, write_json
from d2nn.experiment.artifact import ArtifactStore
from d2nn.experiment.metric import MetricCollection
from d2nn.experiment.spec import ExperimentSpec

RUN_STATUSES = {"created", "running", "completed", "failed"}


@dataclass(slots=True)
class Run:
    path: Path
    spec: ExperimentSpec
    resolved_config: dict[str, Any]
    manifest: dict[str, Any]

    @classmethod
    def load(cls, path: str | Path) -> Run:
        run_path = Path(path).resolve()
        manifest = read_json(run_path / "manifest.json")
        status = manifest.get("status")
        if status not in RUN_STATUSES:
            raise ValueError(f"invalid Run status {status!r}: {run_path}")
        spec = ExperimentSpec.from_dict(read_yaml(run_path / "experiment.yaml"))
        resolved = read_yaml(run_path / "resolved_config.yaml")
        return cls(run_path, spec, resolved, manifest)

    @property
    def run_id(self) -> str:
        return str(self.manifest["run_id"])

    @property
    def experiment_fingerprint(self) -> str:
        return str(self.manifest["experiment_fingerprint"])

    @property
    def status(self) -> str:
        return str(self.manifest["status"])

    @property
    def metrics(self) -> MetricCollection:
        return MetricCollection(self.path / "metrics")

    @property
    def artifacts(self) -> ArtifactStore:
        return ArtifactStore(self.path / "artifacts")

    def checkpoint_path(self, filename: str) -> Path:
        return self.path / "checkpoints" / safe_filename(filename)

    def start(self) -> None:
        self._require_status("created")
        self.manifest["status"] = "running"
        self.manifest["started_at"] = _now_iso()
        self._save_manifest()

    def complete(self, summary: Mapping[str, Any] | None = None) -> None:
        if self.status not in {"created", "running"}:
            raise RuntimeError("only an active Run can be completed")
        payload = dict(summary or {})
        payload.update(
            {
                "run_id": self.run_id,
                "experiment_fingerprint": self.experiment_fingerprint,
            }
        )
        write_json(self.path / "summary.json", payload)
        if self.manifest.get("started_at") is None:
            self.manifest["started_at"] = self.manifest["created_at"]
        self.manifest["status"] = "completed"
        self.manifest["ended_at"] = _now_iso()
        self._save_manifest()

    def fail(self, error: BaseException | str) -> None:
        if self.status not in {"created", "running"}:
            raise RuntimeError("only an active Run can be marked failed")
        self.manifest["status"] = "failed"
        self.manifest["ended_at"] = _now_iso()
        self.manifest["error"] = str(error)
        self._save_manifest()

    def summary(self) -> dict[str, Any] | None:
        path = self.path / "summary.json"
        return read_json(path) if path.is_file() else None

    def provenance(self) -> dict[str, dict[str, Any]]:
        directory = self.path / "provenance"
        return {
            "git": read_json(directory / "git.json"),
            "environment": read_json(directory / "environment.json"),
            "system": read_json(directory / "system.json"),
            "components": read_json(directory / "components.json"),
        }

    def _require_status(self, status: str) -> None:
        if self.status != status:
            raise RuntimeError(f"Run status must be '{status}', got '{self.status}'")

    def _save_manifest(self) -> None:
        write_json(self.path / "manifest.json", self.manifest)


def _now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat()
