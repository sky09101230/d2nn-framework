"""Immutable run snapshots, append-only metrics, and checkpoint identity."""

from __future__ import annotations

import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import torch
from omegaconf import OmegaConf
from torch import nn
from torch.optim import Optimizer

from d2nn.config import config_hash

ARTIFACT_KINDS = {"figures", "fields", "phase_masks", "predictions"}


class CheckpointMismatchError(ValueError):
    """Raised when an in-place resume uses a different resolved configuration."""


@dataclass(slots=True)
class Run:
    root: Path
    path: Path
    run_id: str
    config_hash: str
    resolved_config: dict[str, Any]
    manifest: dict[str, Any]

    @classmethod
    def create(
        cls,
        root: str | Path,
        resolved_config: Mapping[str, Any],
        *,
        command: list[str] | None = None,
        framework_version: str | None = None,
        parent_checkpoint: str | Path | None = None,
        git_root: str | Path | None = None,
    ) -> Run:
        root_path = Path(root).resolve()
        root_path.mkdir(parents=True, exist_ok=True)
        config_copy = json.loads(json.dumps(resolved_config, allow_nan=False))
        digest = config_hash(config_copy)
        timestamp = _now().strftime("%Y%m%dT%H%M%S.%fZ")
        base_id = f"{timestamp}_{digest[:8]}"
        run_id = base_id
        run_path = root_path / run_id
        suffix = 1
        while run_path.exists():
            run_id = f"{base_id}_{suffix}"
            run_path = root_path / run_id
            suffix += 1
        run_path.mkdir()
        for directory in (
            "checkpoints",
            "artifacts/figures",
            "artifacts/fields",
            "artifacts/phase_masks",
            "artifacts/predictions",
            "provenance",
        ):
            (run_path / directory).mkdir(parents=True)

        OmegaConf.save(OmegaConf.create(config_copy), run_path / "config.yaml")
        git = _git_info(Path(git_root).resolve() if git_root else Path.cwd())
        environment = _environment_info()
        system = _system_info()
        created_at = _now_iso()
        manifest: dict[str, Any] = {
            "schema_version": 1,
            "run_id": run_id,
            "config_hash": digest,
            "framework_version": framework_version or _package_version(),
            "command": command if command is not None else list(sys.argv),
            "created_at": created_at,
            "started_at": None,
            "ended_at": None,
            "status": "created",
            "parent_checkpoint": str(Path(parent_checkpoint).resolve())
            if parent_checkpoint is not None
            else None,
            "git": git,
            "environment": environment,
            "system": system,
        }
        _write_json(run_path / "manifest.json", manifest)
        _write_json(run_path / "provenance" / "git.json", git)
        _write_json(run_path / "provenance" / "environment.json", environment)
        _write_json(run_path / "provenance" / "system.json", system)
        return cls(root_path, run_path, run_id, digest, config_copy, manifest)

    @classmethod
    def locate(cls, root: str | Path, run_id: str) -> Path:
        path = Path(root).resolve() / run_id
        if not path.is_dir() or not (path / "manifest.json").is_file():
            raise FileNotFoundError(f"run '{run_id}' was not found under {Path(root).resolve()}")
        return path

    def start(self) -> None:
        self._require_status("created")
        self.manifest["status"] = "running"
        self.manifest["started_at"] = _now_iso()
        self._save_manifest()

    def log_metrics(
        self,
        *,
        step: int,
        split: str,
        metrics: Mapping[str, float | int | torch.Tensor],
        epoch: int | None = None,
    ) -> None:
        if self.manifest["status"] not in {"created", "running"}:
            raise RuntimeError("metrics can only be appended to an active run")
        if step < 0 or epoch is not None and epoch < 0 or not split:
            raise ValueError("step/epoch must be non-negative and split non-empty")
        values: dict[str, float] = {}
        for name, value in metrics.items():
            scalar = float(value.detach()) if isinstance(value, torch.Tensor) else float(value)
            if not name or not math.isfinite(scalar):
                raise ValueError("metrics require non-empty names and finite scalar values")
            values[name] = scalar
        record = {
            "timestamp": _now_iso(),
            "step": int(step),
            "epoch": int(epoch) if epoch is not None else None,
            "split": split,
            "metrics": values,
        }
        _append_jsonl(self.path / "metrics.jsonl", record)

    def complete(self, summary: Mapping[str, Any]) -> None:
        if self.manifest["status"] not in {"created", "running"}:
            raise RuntimeError("only an active run can be completed")
        if self.manifest["started_at"] is None:
            self.manifest["started_at"] = self.manifest["created_at"]
        summary_payload = dict(summary)
        summary_payload.update({"run_id": self.run_id, "config_hash": self.config_hash})
        _write_json(self.path / "summary.json", summary_payload)
        self.manifest["status"] = "completed"
        self.manifest["ended_at"] = _now_iso()
        self._save_manifest()

    def fail(self, error: BaseException | str) -> None:
        if self.manifest["status"] == "completed":
            raise RuntimeError("a completed run cannot be marked failed")
        self.manifest["status"] = "failed"
        self.manifest["ended_at"] = _now_iso()
        self.manifest["error"] = str(error)
        self._save_manifest()

    def save_checkpoint(
        self,
        name: str,
        model: nn.Module,
        optimizer: Optimizer | None = None,
        *,
        step: int,
        epoch: int = 0,
    ) -> Path:
        safe_name = _safe_filename(name, suffix=".pt")
        path = self.path / "checkpoints" / safe_name
        if path.exists():
            raise FileExistsError(f"checkpoint already exists: {path}")
        payload = {
            "metadata": {
                "run_id": self.run_id,
                "config_hash": self.config_hash,
                "framework_version": self.manifest["framework_version"],
                "step": int(step),
                "epoch": int(epoch),
                "saved_at": _now_iso(),
            },
            "model_state": model.state_dict(),
            "optimizer_state": optimizer.state_dict() if optimizer is not None else None,
        }
        torch.save(payload, path)
        return path

    def load_checkpoint(
        self,
        path: str | Path,
        model: nn.Module,
        optimizer: Optimizer | None = None,
        *,
        expected_config_hash: str | None = None,
    ) -> dict[str, Any]:
        payload = torch.load(Path(path), map_location="cpu", weights_only=False)
        if not isinstance(payload, dict) or not isinstance(payload.get("metadata"), dict):
            raise ValueError("checkpoint is missing framework metadata")
        metadata = payload["metadata"]
        expected = expected_config_hash or self.config_hash
        if metadata.get("config_hash") != expected:
            raise CheckpointMismatchError(
                "checkpoint config hash does not match this run; create a derived Run instead"
            )
        model.load_state_dict(payload["model_state"])
        if optimizer is not None and payload.get("optimizer_state") is not None:
            optimizer.load_state_dict(payload["optimizer_state"])
        return metadata

    def artifact_path(self, kind: str, name: str) -> Path:
        if kind not in ARTIFACT_KINDS:
            raise ValueError(f"unknown artifact kind '{kind}'")
        safe_name = _safe_filename(name)
        return self.path / "artifacts" / kind / safe_name

    def register_artifact(
        self,
        kind: str,
        path: str | Path,
        *,
        step: int,
        generator: str,
    ) -> None:
        artifact = Path(path).resolve()
        expected_parent = (self.path / "artifacts" / kind).resolve()
        if kind not in ARTIFACT_KINDS or artifact.parent != expected_parent:
            raise ValueError("artifact must be in its managed Run artifact directory")
        if not artifact.is_file():
            raise FileNotFoundError(artifact)
        _append_jsonl(
            self.path / "artifacts.jsonl",
            {
                "timestamp": _now_iso(),
                "run_id": self.run_id,
                "kind": kind,
                "path": artifact.relative_to(self.path).as_posix(),
                "step": int(step),
                "generator": generator,
            },
        )

    def _require_status(self, status: str) -> None:
        if self.manifest["status"] != status:
            raise RuntimeError(f"run status must be '{status}', got '{self.manifest['status']}'")

    def _save_manifest(self) -> None:
        _write_json(self.path / "manifest.json", self.manifest)


def _now() -> datetime:
    return datetime.now(UTC)


def _now_iso() -> str:
    return _now().isoformat()


def _safe_filename(name: str, suffix: str = "") -> str:
    candidate = name if not suffix or name.endswith(suffix) else f"{name}{suffix}"
    if not candidate or Path(candidate).name != candidate or candidate in {".", ".."}:
        raise ValueError("name must be a single safe filename")
    return candidate


def _package_version() -> str:
    try:
        return importlib.metadata.version("d2nn-framework")
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def _dependency_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def _environment_info() -> dict[str, Any]:
    return {
        "python": platform.python_version(),
        "dependencies": {
            "torch": _dependency_version("torch"),
            "omegaconf": _dependency_version("omegaconf"),
        },
    }


def _system_info() -> dict[str, Any]:
    return {
        "platform": platform.platform(),
        "machine": platform.machine() or "unknown",
        "processor": platform.processor() or "unknown",
        "cuda_available": torch.cuda.is_available(),
        "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
    }


def _git_info(root: Path) -> dict[str, Any]:
    commit = _git_command(root, "rev-parse", "HEAD")
    status = _git_command(root, "status", "--porcelain")
    if status is None:
        return {"root": str(root), "commit": commit or "unknown", "dirty": "unknown"}
    return {"root": str(root), "commit": commit or "unknown", "dirty": bool(status)}


def _git_command(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, path)


def _append_jsonl(path: Path, payload: Mapping[str, Any]) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(payload, ensure_ascii=False, sort_keys=True, allow_nan=False))
        stream.write("\n")
