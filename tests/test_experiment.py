from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from d2nn import (
    ExperimentSpec,
    MetricRecord,
    OptimizerSpec,
    RegistrySet,
    RunQuery,
    RunStore,
    SchedulerSpec,
    TrainingSpec,
    experiment_fingerprint,
)
from d2nn.config import resolve_component
from tests.dummies import ScalePropagation, component, make_spec


def test_experiment_spec_round_trip_and_sections() -> None:
    spec = make_spec()
    restored = ExperimentSpec.from_dict(spec.to_dict())
    assert restored == spec
    assert set(spec.to_dict()) == {"metadata", "scientific", "execution", "recording"}
    assert {"generator", "scorer", "primary_objective", "auxiliary_objective"}.issubset(
        spec.components
    )
    assert spec.name == "dummy_experiment"
    assert spec.tags == ("baseline",)


def test_experiment_fingerprint_excludes_metadata_execution_and_recording() -> None:
    first = make_spec(execution={"seed": 1, "data_root": "A", "workers": 0})
    value = first.to_dict()
    value["metadata"] = {"name": "renamed", "tags": ["other"]}
    value["execution"] = {"seed": 2, "data_root": "B", "workers": 8, "device": "other"}
    value["recording"] = {"metrics": {"enabled": False}, "checkpoints": {"keep": 99}}
    second = ExperimentSpec.from_dict(value)
    assert experiment_fingerprint(first) == experiment_fingerprint(second)


def test_scientific_component_change_changes_fingerprint() -> None:
    assert experiment_fingerprint(make_spec(operator_factor=2.0)) != experiment_fingerprint(
        make_spec(operator_factor=3.0)
    )


def test_training_spec_validates_scheduler_reference() -> None:
    with pytest.raises(ValueError, match="unknown optimizer"):
        TrainingSpec(
            recipe=component("recipe", "dummy"),
            optimizers=(OptimizerSpec(name="known", type="dummy"),),
            schedulers=(SchedulerSpec(name="bad", type="dummy", optimizer="missing"),),
        )


def test_run_store_creates_unique_complete_layout_and_identity(tmp_path: Path) -> None:
    store = RunStore(tmp_path / "runs")
    spec = make_spec()
    first = store.create(spec, command=["dummy"])
    second = store.create(spec, command=["dummy"])
    assert first.run_id != second.run_id
    assert first.experiment_fingerprint == second.experiment_fingerprint
    assert datetime.fromisoformat(first.manifest["created_at"]).utcoffset() == timedelta(0)
    for name in (
        "experiment.yaml",
        "resolved_config.yaml",
        "manifest.json",
        "metrics",
        "checkpoints",
        "artifacts",
        "provenance",
    ):
        assert (first.path / name).exists()


def test_run_lifecycle_summary_and_invalid_terminal_transition(tmp_path: Path) -> None:
    run = RunStore(tmp_path).create(make_spec())
    run.start()
    run.complete({"project_summary": 1})
    assert run.status == "completed"
    assert run.summary() == {
        "project_summary": 1,
        "run_id": run.run_id,
        "experiment_fingerprint": run.experiment_fingerprint,
    }
    with pytest.raises(RuntimeError, match="active"):
        run.fail("late failure")


def test_run_failure_preserves_error(tmp_path: Path) -> None:
    run = RunStore(tmp_path).create(make_spec())
    run.start()
    run.fail(RuntimeError("project error"))
    assert run.status == "failed"
    assert run.manifest["error"] == "project error"


def test_metric_collection_is_append_only_and_open(tmp_path: Path) -> None:
    run = RunStore(tmp_path).create(make_spec())
    first = MetricRecord("custom_score", 1.0, step=0, split="train")
    second = MetricRecord("custom_score", 2.0, step=1, split="train")
    run.metrics.append(first)
    run.metrics.append(second)
    assert run.metrics.load() == (first, second)
    assert run.metrics.names() == ("custom_score",)
    assert run.metrics.history("custom_score") == (first, second)


def test_artifact_store_accepts_open_kind_and_managed_path(tmp_path: Path) -> None:
    run = RunStore(tmp_path).create(make_spec())
    path = run.artifacts.path("payload.bin")
    path.write_bytes(b"value")
    record = run.artifacts.register(
        path,
        name="diagnostic",
        kind="whatever_the_project_needs",
        step=2,
        producer="dummy",
    )
    assert run.artifacts.load() == (record,)
    assert run.artifacts.resolve(record).read_bytes() == b"value"


def test_artifact_store_can_copy_external_file_but_rejects_unmanaged_reference(
    tmp_path: Path,
) -> None:
    run = RunStore(tmp_path / "runs").create(make_spec())
    source = tmp_path / "external.bin"
    source.write_bytes(b"external")
    with pytest.raises(ValueError, match="managed"):
        run.artifacts.register(source, name="external", kind="custom")
    copied = run.artifacts.register(source, name="external", kind="custom", copy=True)
    assert run.artifacts.resolve(copied).read_bytes() == b"external"


def test_checkpoint_container_does_not_prescribe_serialization(tmp_path: Path) -> None:
    run = RunStore(tmp_path).create(make_spec())
    checkpoint = run.checkpoint_path("project.checkpoint")
    checkpoint.write_text("project-owned-format", encoding="utf-8")
    assert checkpoint.read_text(encoding="utf-8") == "project-owned-format"
    with pytest.raises(ValueError):
        run.checkpoint_path("../escape")


def test_run_provenance_is_separate_and_loadable(tmp_path: Path) -> None:
    run = RunStore(tmp_path).create(make_spec())
    provenance = run.provenance()
    assert set(provenance) == {"git", "environment", "system", "components"}
    assert provenance["components"] == {}
    assert "python" in provenance["environment"]
    assert run.experiment_fingerprint == experiment_fingerprint(run.spec)


def test_run_provenance_records_actual_component_resolution(tmp_path: Path) -> None:
    registries = RegistrySet(("optical_operator",))
    registries["optical_operator"].register("scale", ScalePropagation, source="project.registry")
    resolve_component(
        {"category": "optical_operator", "type": "scale", "params": {"factor": 2.0}},
        registries,
        path="scientific.components.system_scale",
    )
    run = RunStore(tmp_path).create(
        make_spec(), component_resolutions=registries.resolution_manifest()
    )
    resolution = run.provenance()["components"]["scientific.components.system_scale"]
    assert resolution["source"] == "project.registry"
    assert resolution["module"] == "tests.dummies"
    assert resolution["class_name"] == "ScalePropagation"
    assert resolution["qualname"] == "ScalePropagation"
    assert resolution["registry_name"] == "scale"
    assert run.manifest["provenance"]["components"] == "provenance/components.json"


def test_run_store_scan_reports_malformed_entry_without_hiding_valid_runs(tmp_path: Path) -> None:
    store = RunStore(tmp_path)
    valid = store.create(make_spec())
    malformed = tmp_path / "malformed"
    malformed.mkdir()
    (malformed / "manifest.json").write_text(json.dumps({"status": "invalid"}), encoding="utf-8")
    scan = store.scan()
    assert [run.run_id for run in scan.runs] == [valid.run_id]
    assert scan.errors[0].path == malformed


def test_run_query_combines_fingerprint_tag_status_and_config_filters(tmp_path: Path) -> None:
    store = RunStore(tmp_path)
    matching_spec = make_spec(tags=("paper", "baseline"))
    matching = store.create(matching_spec)
    matching.complete()
    other = store.create(make_spec(tags=("other",)))
    other.fail("not selected")
    query = RunQuery(
        experiment_fingerprint=matching.experiment_fingerprint,
        tags=frozenset({"paper"}),
        statuses=frozenset({"completed"}),
        config_equals={"execution.workers": 0},
    )
    result = store.query(query)
    assert result.runs == (matching,)
