from __future__ import annotations

import json
from pathlib import Path

import pytest

from d2nn import MetricRecord, Run, RunStore, compare_runs
from tests.dummies import make_spec


def _completed_run(
    store: RunStore,
    *,
    seed: int,
    metric_steps: tuple[int, ...],
    artifact_name: str = "shared",
) -> Run:
    spec = make_spec(execution={"seed": seed, "data_root": f"data-{seed}", "workers": seed})
    run = store.create(spec)
    run.start()
    for step in metric_steps:
        run.metrics.append(MetricRecord("custom_metric", seed + step / 10, step, split="eval"))
    run.metrics.append(MetricRecord(f"only_{seed}", 1.0, 0))
    path = run.artifacts.path(f"artifact-{seed}.bin")
    path.write_bytes(str(seed).encode())
    run.artifacts.register(path, name=artifact_name, kind="project_kind", step=0)
    run.complete({"seed": seed})
    return run


def test_compare_returns_structured_diffs_metrics_and_artifacts(tmp_path: Path) -> None:
    store = RunStore(tmp_path)
    first = _completed_run(store, seed=1, metric_steps=(0, 1, 2))
    second = _completed_run(store, seed=2, metric_steps=(1, 2, 3))
    result = compare_runs((first, second))
    config_paths = {difference.path for difference in result.config_differences}
    assert {"execution.seed", "execution.data_root", "execution.workers"}.issubset(config_paths)
    assert [metric.name for metric in result.metrics] == ["custom_metric"]
    assert result.metrics[0].common_coordinates == ((1, None, "eval"), (2, None, "eval"))
    assert [(artifact.name, artifact.kind) for artifact in result.artifacts] == [
        ("shared", "project_kind")
    ]
    json.dumps(result.to_dict(), allow_nan=False)


def test_compare_uses_artifact_intersection(tmp_path: Path) -> None:
    store = RunStore(tmp_path)
    first = _completed_run(store, seed=1, metric_steps=(0,), artifact_name="first")
    second = _completed_run(store, seed=2, metric_steps=(0,), artifact_name="second")
    assert compare_runs((first, second)).artifacts == ()


def test_compare_requires_distinct_multiple_runs(tmp_path: Path) -> None:
    run = _completed_run(RunStore(tmp_path), seed=1, metric_steps=(0,))
    with pytest.raises(ValueError, match="at least two"):
        compare_runs((run,))
    with pytest.raises(ValueError, match="distinct"):
        compare_runs((run, run))
