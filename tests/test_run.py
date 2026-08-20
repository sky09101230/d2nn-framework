from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
import torch

from d2nn import CheckpointMismatchError, Run


def base_config(distance: float = 0.1) -> dict[str, object]:
    return {"optical_system": {"operators": [{"type": "asm", "distance": distance}]}}


def test_runs_are_unique_immutable_snapshots(tmp_path: Path) -> None:
    first = Run.create(tmp_path, base_config(), command=["test"])
    second = Run.create(tmp_path, base_config(), command=["test"])
    changed = Run.create(tmp_path, base_config(0.2), command=["test"])
    assert first.run_id != second.run_id
    assert first.config_hash == second.config_hash
    assert first.config_hash != changed.config_hash
    assert (first.path / "config.yaml").is_file()
    assert Run.locate(tmp_path, first.run_id) == first.path


def test_manifest_records_dirty_git_state(tmp_path: Path) -> None:
    repository = tmp_path / "repo"
    repository.mkdir()
    subprocess.run(["git", "init"], cwd=repository, check=True, capture_output=True)
    (repository / "untracked.txt").write_text("dirty", encoding="utf-8")
    run = Run.create(tmp_path / "runs", base_config(), git_root=repository)
    assert run.manifest["git"]["dirty"] is True
    assert run.manifest["git"]["commit"] == "unknown"
    assert run.manifest["environment"]["python"]
    assert run.manifest["system"]["platform"]


def test_metrics_survive_failed_run_and_status_is_not_completed(tmp_path: Path) -> None:
    run = Run.create(tmp_path, base_config())
    run.start()
    run.log_metrics(step=0, epoch=0, split="train", metrics={"loss": 1.25})
    run.fail(RuntimeError("intentional"))
    records = [json.loads(line) for line in (run.path / "metrics.jsonl").read_text().splitlines()]
    manifest = json.loads((run.path / "manifest.json").read_text())
    assert records[0]["metrics"]["loss"] == 1.25
    assert manifest["status"] == "failed"
    assert not (run.path / "summary.json").exists()


def test_checkpoint_round_trip_hash_validation_and_parent(tmp_path: Path) -> None:
    config = base_config()
    run = Run.create(tmp_path / "runs", config)
    model = torch.nn.Linear(3, 2)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    original = {name: value.detach().clone() for name, value in model.state_dict().items()}
    checkpoint = run.save_checkpoint("step-1", model, optimizer, step=1, epoch=0)
    with torch.no_grad():
        for parameter in model.parameters():
            parameter.add_(5)
    metadata = run.load_checkpoint(checkpoint, model, optimizer)
    assert metadata["run_id"] == run.run_id
    for name, value in model.state_dict().items():
        torch.testing.assert_close(value, original[name])

    with pytest.raises(CheckpointMismatchError):
        run.load_checkpoint(checkpoint, model, expected_config_hash="different")

    derived = Run.create(tmp_path / "runs", base_config(0.2), parent_checkpoint=checkpoint)
    assert derived.manifest["parent_checkpoint"] == str(checkpoint.resolve())


def test_artifact_registration_and_completed_summary(tmp_path: Path) -> None:
    run = Run.create(tmp_path, base_config())
    run.start()
    phase_path = run.artifact_path("phase_masks", "phase-0.txt")
    phase_path.write_text("phase", encoding="utf-8")
    run.register_artifact("phase_masks", phase_path, step=0, generator="test")
    run.complete({"metrics": {"loss": 0.5}})
    manifest = json.loads((run.path / "manifest.json").read_text())
    summary = json.loads((run.path / "summary.json").read_text())
    artifact = json.loads((run.path / "artifacts.jsonl").read_text())
    assert manifest["status"] == "completed"
    assert summary["run_id"] == run.run_id
    assert summary["config_hash"] == run.config_hash
    assert artifact["step"] == 0
    assert artifact["kind"] == "phase_masks"


def test_run_rejects_checkpoint_or_artifact_overwrite(tmp_path: Path) -> None:
    run = Run.create(tmp_path, base_config())
    model = torch.nn.Linear(1, 1)
    run.save_checkpoint("best", model, step=0)
    with pytest.raises(FileExistsError):
        run.save_checkpoint("best", model, step=1)
    outside = tmp_path / "outside.txt"
    outside.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        run.register_artifact("figures", outside, step=0, generator="test")
