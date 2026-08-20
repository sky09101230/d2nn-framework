from __future__ import annotations


def test_public_package_exports_only_framework_concepts() -> None:
    import d2nn

    expected = {
        "ExperimentSpec",
        "Field",
        "MetricRecord",
        "OpticalSystem",
        "Registry",
        "RunStore",
        "compare_runs",
    }
    assert expected.issubset(set(d2nn.__all__))
    forbidden = {
        "AmplitudeEncoder",
        "AngularSpectrumPropagation",
        "PhaseOnlyModulator",
        "RegionDetector",
        "ClassificationObjective",
        "Accuracy",
        "SupervisedRecipe",
    }
    assert forbidden.isdisjoint(set(d2nn.__all__))
