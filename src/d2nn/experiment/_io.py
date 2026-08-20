"""Small filesystem helpers shared by experiment services."""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from omegaconf import DictConfig, OmegaConf


def write_json(path: Path, payload: Mapping[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, path)


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"JSON root must be a mapping: {path}")
    return cast(dict[str, Any], value)


def append_jsonl(path: Path, payload: Mapping[str, Any]) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(payload, ensure_ascii=False, sort_keys=True, allow_nan=False))
        stream.write("\n")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"JSONL record must be a mapping: {path}:{line_number}")
            records.append(cast(dict[str, Any], value))
    return records


def write_yaml(path: Path, payload: Mapping[str, Any]) -> None:
    OmegaConf.save(OmegaConf.create(dict(payload)), path)


def read_yaml(path: Path) -> dict[str, Any]:
    value = OmegaConf.load(path)
    if not isinstance(value, DictConfig):
        raise ValueError(f"YAML root must be a mapping: {path}")
    plain = OmegaConf.to_container(value, resolve=True)
    if not isinstance(plain, dict):
        raise ValueError(f"YAML root must be a mapping: {path}")
    return cast(dict[str, Any], plain)


def safe_filename(name: str) -> str:
    if not name or Path(name).name != name or name in {".", ".."}:
        raise ValueError("name must be a single safe filename")
    return name
