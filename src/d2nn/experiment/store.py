"""Creation, loading, discovery, and query of filesystem Runs."""

from __future__ import annotations

import importlib.metadata
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from d2nn.experiment._io import write_json, write_yaml
from d2nn.experiment.artifact import ArtifactStore
from d2nn.experiment.identity import experiment_fingerprint
from d2nn.experiment.metric import MetricCollection
from d2nn.experiment.provenance import collect_provenance
from d2nn.experiment.query import RunQuery
from d2nn.experiment.run import Run
from d2nn.experiment.spec import ExperimentSpec


@dataclass(frozen=True, slots=True)
class RunScanError:
    path: Path
    error: str


@dataclass(frozen=True, slots=True)
class RunScan:
    runs: tuple[Run, ...]
    errors: tuple[RunScanError, ...] = ()


class RunStore:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def create(
        self,
        spec: ExperimentSpec,
        resolved_config: dict[str, Any] | None = None,
        *,
        command: list[str] | None = None,
        framework_version: str | None = None,
        git_root: str | Path | None = None,
        component_resolutions: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> Run:
        fingerprint = experiment_fingerprint(spec)
        run_id, run_path = self._allocate(fingerprint)
        for directory in ("metrics", "checkpoints", "artifacts", "provenance"):
            (run_path / directory).mkdir(parents=True)
        MetricCollection(run_path / "metrics")
        ArtifactStore(run_path / "artifacts")

        resolved = dict(resolved_config if resolved_config is not None else spec.to_dict())
        write_yaml(run_path / "experiment.yaml", spec.to_dict())
        write_yaml(run_path / "resolved_config.yaml", resolved)
        provenance = collect_provenance(git_root)
        for name, value in provenance.items():
            write_json(run_path / "provenance" / f"{name}.json", value)
        write_json(
            run_path / "provenance" / "components.json",
            {path: dict(record) for path, record in (component_resolutions or {}).items()},
        )

        now = datetime.now(timezone.utc).isoformat()
        manifest: dict[str, Any] = {
            "schema_version": 1,
            "run_id": run_id,
            "experiment_fingerprint": fingerprint,
            "experiment_name": spec.name,
            "tags": list(spec.tags),
            "status": "created",
            "created_at": now,
            "started_at": None,
            "ended_at": None,
            "framework_version": framework_version or _framework_version(),
            "command": command if command is not None else list(sys.argv),
            "provenance": {
                "git": "provenance/git.json",
                "environment": "provenance/environment.json",
                "system": "provenance/system.json",
                "components": "provenance/components.json",
            },
        }
        write_json(run_path / "manifest.json", manifest)
        return Run(run_path, spec, resolved, manifest)

    def load(self, run_id: str) -> Run:
        path = self.root / run_id
        if not path.is_dir():
            raise FileNotFoundError(f"Run '{run_id}' was not found under {self.root}")
        return Run.load(path)

    def scan(self) -> RunScan:
        runs: list[Run] = []
        errors: list[RunScanError] = []
        for path in sorted(self.root.iterdir(), key=lambda item: item.name):
            if not path.is_dir():
                continue
            try:
                runs.append(Run.load(path))
            except (OSError, ValueError, KeyError) as exc:
                errors.append(RunScanError(path=path, error=str(exc)))
        return RunScan(tuple(runs), tuple(errors))

    def query(self, query: RunQuery) -> RunScan:
        scan = self.scan()
        return RunScan(tuple(run for run in scan.runs if query.matches(run)), scan.errors)

    def _allocate(self, fingerprint: str) -> tuple[str, Path]:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        base = f"{timestamp}_{fingerprint[:8]}"
        run_id = base
        path = self.root / run_id
        suffix = 1
        while path.exists():
            run_id = f"{base}_{suffix}"
            path = self.root / run_id
            suffix += 1
        path.mkdir()
        return run_id, path


def _framework_version() -> str:
    try:
        return importlib.metadata.version("d2nn-framework")
    except importlib.metadata.PackageNotFoundError:
        return "unknown"
