from __future__ import annotations

import json
from pathlib import Path

import torch

from d2nn import Run, Sample, Trainer
from d2nn.config import build_experiment, load_config

ROOT = Path(__file__).resolve().parents[1]


def test_offline_mnist_vertical_slice_and_checkpoint_round_trip(tmp_path: Path) -> None:
    config = load_config(
        ROOT / "configs" / "mnist.yaml",
        [f"run.root={tmp_path.as_posix()}", "data.download=false"],
    )
    torch.manual_seed(7)
    built = build_experiment(config)
    assert built.dataset.download is False
    sample = Sample(
        input=torch.rand(4, 1, 28, 28),
        target=torch.tensor([0, 1, 2, 3]),
        metadata={"source": "offline-memory"},
    )
    trainer = Trainer(built.model, built.recipe, built.optimizer)
    phase = built.model.optical_system.operators[1].phase
    before = phase.detach().clone()

    run = Run.create(tmp_path, config, command=["pytest", "offline-reference"])
    run.start()
    result = trainer.train_step(sample)
    assert torch.isfinite(result.losses.total)
    assert phase.grad is not None
    assert not torch.equal(before, phase.detach())
    run.log_metrics(
        step=0,
        epoch=0,
        split="train",
        metrics={**result.losses.detached(), **result.detached_metrics()},
    )

    built.model.eval()
    with torch.no_grad():
        prediction_before = built.model(sample).prediction
    assert prediction_before is not None and prediction_before.shape == (4, 10)
    checkpoint = run.save_checkpoint("last", built.model, built.optimizer, step=1, epoch=0)

    phase_artifact = run.artifact_path("phase_masks", "layer-0.pt")
    torch.save(phase.detach(), phase_artifact)
    run.register_artifact("phase_masks", phase_artifact, step=1, generator="reference-test")
    run.complete(
        {
            "steps": 1,
            "accuracy": result.detached_metrics()["accuracy"],
            "benchmark": False,
        }
    )

    torch.manual_seed(99)
    reloaded = build_experiment(config)
    metadata = run.load_checkpoint(checkpoint, reloaded.model, reloaded.optimizer)
    reloaded.model.eval()
    with torch.no_grad():
        prediction_after = reloaded.model(sample).prediction
    assert prediction_after is not None
    torch.testing.assert_close(prediction_after, prediction_before)

    manifest = json.loads((run.path / "manifest.json").read_text(encoding="utf-8"))
    summary = json.loads((run.path / "summary.json").read_text(encoding="utf-8"))
    checkpoint_payload = torch.load(checkpoint, map_location="cpu", weights_only=False)
    metrics = [
        json.loads(line)
        for line in (run.path / "metrics.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert manifest["status"] == "completed"
    assert summary["benchmark"] is False
    assert summary["run_id"] == manifest["run_id"] == metadata["run_id"]
    assert summary["config_hash"] == manifest["config_hash"]
    assert checkpoint_payload["metadata"]["config_hash"] == manifest["config_hash"]
    assert metrics[0]["step"] == 0
    assert (run.path / "artifacts.jsonl").is_file()
    assert Run.locate(tmp_path, run.run_id) == run.path


def test_reference_config_is_complete_and_has_no_accuracy_gate() -> None:
    config = load_config(ROOT / "configs" / "mnist.yaml")
    assert config["data"]["type"] == "mnist"
    assert config["encoder"]["type"] == "amplitude"
    assert [entry["type"] for entry in config["optical_system"]["operators"]] == [
        "asm",
        "phase_only",
        "asm",
    ]
    assert config["readout"]["type"] == "region_detector"
    assert config["objective"]["type"] == "classification"
    assert config["training"]["recipe"]["type"] == "supervised"
    assert "accuracy_threshold" not in str(config)
