from __future__ import annotations


def test_public_package_imports() -> None:
    import d2nn

    assert d2nn.__version__ == "0.1.0"
    assert d2nn.Field is not None
    assert d2nn.OpticalSystem is not None
