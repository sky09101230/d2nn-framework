"""Build framework objects from resolved concept-oriented configuration."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import torch
from torch.optim import Optimizer

from d2nn.config.registry import ConfigError, RegistrySet
from d2nn.data import MNISTData
from d2nn.encoders import AmplitudeEncoder
from d2nn.metrics import Accuracy, Metric
from d2nn.models import TaskModel
from d2nn.objectives import ClassificationObjective, Objective
from d2nn.optics import (
    AngularSpectrumPropagation,
    OpticalOperator,
    OpticalSystem,
    PhaseOnlyModulator,
)
from d2nn.readouts import RegionDetector
from d2nn.training import SupervisedRecipe, TrainingRecipe

REGISTRY_CATEGORIES = (
    "dataset",
    "encoder",
    "optical_operator",
    "readout",
    "objective",
    "metric",
    "training_recipe",
)


@dataclass(slots=True)
class BuiltExperiment:
    dataset: Any
    model: TaskModel
    objective: Objective
    metrics: dict[str, Metric]
    recipe: TrainingRecipe
    optimizer: Optimizer
    component_sources: dict[str, str]
    resolved_config: dict[str, Any]


def default_registries() -> RegistrySet:
    registries = RegistrySet(REGISTRY_CATEGORIES)
    registries["dataset"].register("mnist", MNISTData)
    registries["encoder"].register("amplitude", AmplitudeEncoder)
    registries["optical_operator"].register("asm", AngularSpectrumPropagation)
    registries["optical_operator"].register("phase_only", PhaseOnlyModulator)
    registries["readout"].register("region_detector", RegionDetector)
    registries["objective"].register("classification", ClassificationObjective)
    registries["metric"].register("accuracy", Accuracy)
    registries["training_recipe"].register("supervised", SupervisedRecipe)
    return registries


def build_experiment(
    resolved_config: Mapping[str, Any], registries: RegistrySet | None = None
) -> BuiltExperiment:
    registries = registries or default_registries()
    config = dict(resolved_config)
    sources: dict[str, str] = {}

    data_config = _mapping_at(config, "data")
    dataset = _create(registries, "dataset", data_config, "data", sources)
    encoder_config = _mapping_at(config, "encoder")
    encoder = _create(registries, "encoder", encoder_config, "encoder", sources)

    system_config = _mapping_at(config, "optical_system")
    operator_configs = system_config.get("operators")
    if not isinstance(operator_configs, list) or not operator_configs:
        raise ConfigError("optical_system.operators must be a non-empty list")
    operators: list[OpticalOperator] = []
    for index, operator_config in enumerate(operator_configs):
        if not isinstance(operator_config, Mapping):
            raise ConfigError(f"optical_system.operators[{index}] must be a mapping")
        operator = _create(
            registries,
            "optical_operator",
            operator_config,
            f"optical_system.operators[{index}]",
            sources,
        )
        if not isinstance(operator, OpticalOperator):
            raise ConfigError(f"optical_system.operators[{index}] did not build OpticalOperator")
        operators.append(operator)
    optical_system = OpticalSystem(operators)

    readout = _create(registries, "readout", _mapping_at(config, "readout"), "readout", sources)
    model = TaskModel(encoder, optical_system, readout)

    objective = _create(
        registries, "objective", _mapping_at(config, "objective"), "objective", sources
    )
    if not isinstance(objective, Objective):
        raise ConfigError("objective registry result does not implement Objective")

    metrics_config = config.get("metrics", [])
    if not isinstance(metrics_config, list):
        raise ConfigError("metrics must be a list")
    metrics: dict[str, Metric] = {}
    for index, metric_config in enumerate(metrics_config):
        if not isinstance(metric_config, Mapping):
            raise ConfigError(f"metrics[{index}] must be a mapping")
        metric_values = dict(metric_config)
        metric_name = metric_values.pop("name", metric_values.get("type", f"metric_{index}"))
        if not isinstance(metric_name, str) or not metric_name:
            raise ConfigError(f"metrics[{index}].name must be a non-empty string")
        metric = _create(registries, "metric", metric_values, f"metrics[{index}]", sources)
        if not isinstance(metric, Metric):
            raise ConfigError(f"metrics[{index}] registry result does not implement Metric")
        if metric_name in metrics:
            raise ConfigError(f"duplicate metric output name '{metric_name}'")
        metrics[metric_name] = metric

    training = _mapping_at(config, "training")
    recipe_config = dict(_mapping_at(training, "recipe", prefix="training"))
    recipe_config.update({"objective": objective, "metrics": metrics})
    recipe = _create(registries, "training_recipe", recipe_config, "training.recipe", sources)
    if not isinstance(recipe, TrainingRecipe):
        raise ConfigError("training.recipe registry result does not implement TrainingRecipe")
    optimizer = _build_optimizer(model, _mapping_at(training, "optimizer", prefix="training"))
    return BuiltExperiment(
        dataset=dataset,
        model=model,
        objective=objective,
        metrics=metrics,
        recipe=recipe,
        optimizer=optimizer,
        component_sources=sources,
        resolved_config=config,
    )


def _mapping_at(config: Mapping[str, Any], key: str, *, prefix: str = "") -> Mapping[str, Any]:
    value = config.get(key)
    path = f"{prefix}.{key}" if prefix else key
    if not isinstance(value, Mapping):
        raise ConfigError(f"{path} must be a mapping")
    return value


def _create(
    registries: RegistrySet,
    category: str,
    config: Mapping[str, Any],
    path: str,
    sources: dict[str, str],
) -> Any:
    type_name = config.get("type")
    value = registries[category].create(config, path=path)
    if isinstance(type_name, str):
        sources[path] = registries[category].source_for(type_name)
    return value


def _build_optimizer(model: TaskModel, config: Mapping[str, Any]) -> Optimizer:
    values = dict(config)
    type_name = values.pop("type", None)
    try:
        if type_name == "adam":
            return torch.optim.Adam(model.parameters(), **values)
        if type_name == "sgd":
            return torch.optim.SGD(model.parameters(), **values)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"training.optimizer invalid '{type_name}': {exc}") from exc
    raise ConfigError("training.optimizer.type must be one of: adam, sgd")
