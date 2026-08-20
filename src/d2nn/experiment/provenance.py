"""Execution provenance collection."""

from __future__ import annotations

import importlib.metadata
import platform
import subprocess
from pathlib import Path
from typing import Any

import torch


def collect_provenance(git_root: str | Path | None = None) -> dict[str, dict[str, Any]]:
    root = Path(git_root).resolve() if git_root is not None else Path.cwd()
    return {
        "git": _git_info(root),
        "environment": {
            "python": platform.python_version(),
            "dependencies": {
                "torch": _dependency_version("torch"),
                "omegaconf": _dependency_version("omegaconf"),
            },
        },
        "system": {
            "platform": platform.platform(),
            "machine": platform.machine() or "unknown",
            "processor": platform.processor() or "unknown",
            "cuda_available": torch.cuda.is_available(),
            "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
        },
    }


def _dependency_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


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
    return result.stdout.strip() if result.returncode == 0 else None
