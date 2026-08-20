"""Optional real-MNIST integration example; this is not an accuracy benchmark."""

from __future__ import annotations

import argparse
from pathlib import Path

import torch

from d2nn import Run, Sample, Trainer
from d2nn.config import build_experiment, load_config

ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "configs" / "mnist.yaml")
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--max-steps", type=int, default=100)
    parser.add_argument("--runs", type=Path, default=ROOT / "runs")
    parser.add_argument("override", nargs="*", help="OmegaConf dot-list overrides")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    overrides = list(args.override)
    if args.download:
        overrides.append("data.download=true")
    overrides.append(f"run.root={args.runs.as_posix()}")
    config = load_config(args.config, overrides)
    torch.manual_seed(int(config["experiment"]["seed"]))
    built = build_experiment(config)
    loader = built.dataset.make_loader(train=True)
    trainer = Trainer(built.model, built.recipe, built.optimizer)
    run = Run.create(config["run"]["root"], config, command=["train_mnist.py", *overrides])
    run.start()
    step = 0
    try:
        for epoch in range(args.epochs):
            for images, targets in loader:
                result = trainer.train_step(Sample(images, targets, {"dataset": "MNIST"}))
                values = result.losses.detached()
                values.update(result.detached_metrics())
                run.log_metrics(step=step, epoch=epoch, split="train", metrics=values)
                step += 1
                if step >= args.max_steps:
                    break
            if step >= args.max_steps:
                break
        checkpoint = run.save_checkpoint(
            "last", built.model, built.optimizer, step=step, epoch=max(args.epochs - 1, 0)
        )
        run.complete({"steps": step, "checkpoint": checkpoint.name, "benchmark": False})
    except BaseException as exc:
        run.fail(exc)
        raise
    print(run.path)


if __name__ == "__main__":
    main()
