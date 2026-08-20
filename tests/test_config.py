from __future__ import annotations

from pathlib import Path

import pytest

from d2nn import RegistrySet
from d2nn.config import (
    ConfigError,
    canonical_hash,
    compose_config,
    experiment_from_config,
    experiment_to_config,
    resolve_component,
    resolve_config,
    validate_component_mapping,
    validate_config,
)
from tests.dummies import ScalePropagation, make_spec


def test_canonical_hash_ignores_mapping_insertion_order() -> None:
    assert canonical_hash({"a": 1, "b": {"x": 2}}) == canonical_hash({"b": {"x": 2}, "a": 1})


def test_resolve_config_rejects_python_import_targets() -> None:
    with pytest.raises(ConfigError, match="forbidden"):
        resolve_config({"scientific": {"_target_": "project.Value"}, "execution": {}})


def test_component_validation_and_project_registry_resolution() -> None:
    config = {"category": "optical_operator", "type": "scale", "params": {"factor": 4.0}}
    assert validate_component_mapping(config, path="operator") == config
    registries = RegistrySet(("optical_operator",))
    registries["optical_operator"].register("scale", ScalePropagation, source="project")
    component = resolve_component(config, registries, path="operator")
    assert isinstance(component, ScalePropagation)
    assert component.factor == 4.0
    assert registries.resolution_manifest()["operator"]["registry_name"] == "scale"


def test_config_validation_requires_three_domains() -> None:
    value = make_spec().to_dict()
    assert validate_config(value) == value
    del value["recording"]
    with pytest.raises(ConfigError, match="recording"):
        validate_config(value)


def test_component_validation_reports_path_before_construction() -> None:
    with pytest.raises(ConfigError, match=r"scientific\.encoder\.type"):
        validate_component_mapping({"category": "encoder", "params": {}}, path="scientific.encoder")


def test_experiment_schema_round_trip() -> None:
    spec = make_spec()
    assert experiment_from_config(experiment_to_config(spec)) == spec


def test_grouped_composition_and_override_precedence(tmp_path: Path) -> None:
    root = tmp_path / "configs"
    (root / "encoder").mkdir(parents=True)
    (root / "experiment").mkdir()
    (root / "encoder" / "local.yaml").write_text(
        "category: encoder\ntype: dummy_encoder\nparams:\n  width: 2\n", encoding="utf-8"
    )
    (root / "experiment" / "demo.yaml").write_text(
        "defaults:\n  - encoder: local\nscientific:\n  label: demo\nexecution:\n  workers: 0\n",
        encoding="utf-8",
    )
    value = compose_config(root, "demo", ("encoder.params.width=4", "execution.workers=2"))
    assert value["encoder"]["params"]["width"] == 4
    assert value["scientific"]["label"] == "demo"
    assert value["execution"]["workers"] == 2


def test_grouped_composition_rejects_invalid_defaults(tmp_path: Path) -> None:
    root = tmp_path / "configs"
    (root / "experiment").mkdir(parents=True)
    (root / "experiment" / "bad.yaml").write_text(
        "defaults:\n  - encoder: one\n    metric: two\n", encoding="utf-8"
    )
    with pytest.raises(ConfigError, match="exactly one group"):
        compose_config(root, "bad")
