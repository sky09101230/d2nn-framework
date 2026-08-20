from __future__ import annotations

from pathlib import Path

import pytest
import torch

from d2nn import OpticalSystem
from d2nn.config import (
    ComponentRegistry,
    ConfigError,
    build_experiment,
    config_hash,
    default_registries,
    load_config,
    resolve_config,
)
from d2nn.fields import Field
from d2nn.optics import OpticalOperator

ROOT = Path(__file__).resolve().parents[1]


def test_mnist_config_resolves_and_builds_in_declared_order() -> None:
    config = load_config(ROOT / "configs" / "mnist.yaml")
    built = build_experiment(config)
    assert isinstance(built.model.optical_system, OpticalSystem)
    assert [operator.trace_name for operator in built.model.optical_system.operators] == [
        "asm",
        "phase_only",
        "asm",
    ]
    assert config["optical_system"]["operators"][0]["type"] == "asm"
    assert "_target_" not in str(config)


def test_overrides_and_defaults_have_deterministic_hash() -> None:
    path = ROOT / "configs" / "mnist.yaml"
    first = load_config(path, ["training.optimizer.lr=0.002"])
    second = load_config(path, ["training.optimizer.lr=0.002"])
    assert first["training"]["optimizer"]["lr"] == 0.002
    assert config_hash(first) == config_hash(second)
    assert config_hash(first) != config_hash(load_config(path))


def test_public_config_rejects_import_target() -> None:
    with pytest.raises(ConfigError, match="forbidden"):
        resolve_config({"encoder": {"_target_": "package.Encoder"}})


def test_registry_rejects_duplicate_registration() -> None:
    registry = ComponentRegistry("encoder")
    registry.register("custom", object)
    with pytest.raises(ConfigError, match="duplicate encoder"):
        registry.register("custom", object)


class ProjectIdentity(OpticalOperator):
    def __init__(self) -> None:
        super().__init__()
        self.gain = torch.nn.Parameter(torch.tensor(1.0))

    def forward(self, field: Field) -> Field:
        return Field(field.data * self.gain, field.wavelength, field.spacing)


def test_project_local_component_resolves_without_core_edit() -> None:
    registries = default_registries()
    registries["optical_operator"].register(
        "project_identity", ProjectIdentity, source="tests.project"
    )
    config = load_config(ROOT / "configs" / "mnist.yaml")
    config["optical_system"]["operators"] = [{"type": "project_identity"}]
    built = build_experiment(config, registries)
    assert isinstance(built.model.optical_system.operators[0], ProjectIdentity)
    assert built.component_sources["optical_system.operators[0]"] == "tests.project"


def test_unknown_type_and_invalid_parameter_report_config_path() -> None:
    config = load_config(ROOT / "configs" / "mnist.yaml")
    config["optical_system"]["operators"][0]["type"] = "missing"
    with pytest.raises(ConfigError, match=r"optical_system\.operators\[0\]\.type"):
        build_experiment(config)

    config = load_config(ROOT / "configs" / "mnist.yaml")
    config["encoder"]["unexpected"] = True
    with pytest.raises(ConfigError, match="encoder invalid"):
        build_experiment(config)
