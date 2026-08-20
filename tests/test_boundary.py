from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "src" / "d2nn"


def test_core_contains_only_framework_packages() -> None:
    directories = {
        path.name
        for path in CORE.iterdir()
        if path.is_dir() and any(child.suffix == ".py" for child in path.rglob("*.py"))
    }
    assert directories == {"config", "contracts", "experiment", "runtime"}


def test_project_metadata_and_tools_target_python_310() -> None:
    config = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'requires-python = ">=3.10"' in config
    assert 'target-version = "py310"' in config
    assert 'python_version = "3.10"' in config


def test_core_has_no_concrete_prototype_implementations() -> None:
    forbidden = {
        "AmplitudeEncoder",
        "AngularSpectrumPropagation",
        "PhaseOnlyModulator",
        "RegionDetector",
        "ClassificationObjective",
        "Accuracy",
        "SupervisedRecipe",
        "torchvision",
        "ARTIFACT_KINDS",
    }
    source = "\n".join(
        path.read_text(encoding="utf-8")
        for path in CORE.rglob("*.py")
        if "__pycache__" not in path.parts
    )
    assert all(name not in source for name in forbidden)


def test_template_has_no_scientific_implementation() -> None:
    template = ROOT / "project_template"
    python_files = list(template.rglob("*.py"))
    assert [path.relative_to(template).as_posix() for path in python_files] == [
        "src/project/__init__.py"
    ]
    assert "class " not in python_files[0].read_text(encoding="utf-8")
    assert "def " not in python_files[0].read_text(encoding="utf-8")
    assert (template / "src" / "project" / "visualization").is_dir()


def test_tests_are_offline_cpu_neutral_and_do_not_import_dataset_package() -> None:
    tests_source = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (ROOT / "tests").glob("*.py")
        if path.name != "test_boundary.py"
    )
    assert "torchvision" not in tests_source
    assert "requests.get" not in tests_source
    assert ".cuda(" not in tests_source
    assert "download=True" not in tests_source


def test_framework_boundary_document_contains_normative_exclusions() -> None:
    boundary = (ROOT / "docs" / "FRAMEWORK_BOUNDARY.md").read_text(encoding="utf-8")
    for item in (
        "dataset implementation",
        "propagation algorithm",
        "modulation mechanism",
        "task-specific readout",
        "task-specific objective",
        "task-specific metric",
        "optimizer algorithm",
        "scheduler algorithm",
        "paper-specific training recipe",
    ):
        assert item in boundary
