# D2NN Framework

D2NN Framework is a thin PyTorch research foundation for experiments that must be
reconstructable, configurable, and traceable. It keeps three layers separate:

1. **Framework** — stable field, optical, task, configuration, and run contracts.
2. **Research project** — experiment configs and project-local components.
3. **Future Skill** — agent guidance for init, audit, migrate, validate, and upgrade.

The v0.1 data flow is:

```text
Sample -> Encoder -> Field -> OpticalSystem -> Field
       -> Readout -> OutputBundle -> Objective -> LossBundle
```

Propagation and modulation are independent `Field -> Field` operators. Experimental
components belong in a research project first and can be registered by a stable type
name without editing the framework core.

## Scope

v0.1 covers a scalar, single-wavelength complex field, angular-spectrum propagation,
phase-only modulation, structured task/training contracts, concept-oriented YAML,
immutable run provenance, and an MNIST integration example. It does not claim complete
multi-wavelength, Jones-field, partial-coherence, meta-atom, distributed-training, or
agent-Skill support.

## Development

```powershell
python -m pip install -e ".[dev]" --no-deps
python -m pytest -q
python -m ruff check .
python -m mypy src
```

The automated MNIST vertical-slice test is offline and checks contracts, gradients,
checkpoint identity, and run artifacts. It is not a model-accuracy benchmark.

## Optional real-MNIST integration example

Install the optional torchvision dependency and explicitly allow the example to download
MNIST if it is not already present:

```powershell
python -m pip install -e ".[mnist]"
python examples/train_mnist.py --download --epochs 1 --max-steps 100
```

The command creates an immutable Run under `runs/`. Its output is an integration example,
not a tuned or publishable MNIST accuracy benchmark. Automated tests never download MNIST,
require CUDA, or depend on a pre-existing dataset.
