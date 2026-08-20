# Implementation Handoff

## Implemented

- Installable `src/d2nn` Python package with public Field, optical, task, configuration,
  training, and experiment-run contracts.
- Scalar single-wavelength complex `Field` with SI wavelength/spacing metadata and
  differentiable derived quantities.
- Independent angular-spectrum propagation and phase-only modulation operators composed
  by `OpticalSystem`, including opt-in execution trace.
- Structured Sample, OutputBundle, LossBundle, Encoder, Readout, Objective, Metric,
  TaskModel, TrainingRecipe, and Trainer boundaries.
- OmegaConf YAML composition, category-scoped Registry, project-local component sources,
  fail-fast validation, and canonical resolved-config hashing.
- Immutable Run directories, Git/environment/system provenance, append-only metrics,
  explicit lifecycle state, checkpoint identity/resume checks, and artifact registration.
- Offline MNIST vertical slice plus an optional real-MNIST integration command.

## Verified

- `pytest -q` -> `36 passed`.
- `python -m ruff check .` -> all checks passed.
- `python -m ruff format --check .` -> 43 files already formatted.
- `python -m mypy src` -> no issues in 35 source files.
- `python -m compileall -q src tests examples` -> passed.
- `git diff --check` -> passed.
- Offline test scan found no network, CUDA, HTTP, or forced-download use under `tests/`.
- `python -m pip wheel . --no-deps --no-build-isolation --wheel-dir dist` -> built
  `d2nn_framework-0.1.0-py3-none-any.whl`.
- Final wheel installed without dependencies and imported from outside the repository under
  isolated Python as version `0.1.0`; editable installation was restored afterwards.
- `openspec validate --all --strict --no-interactive` -> `1 passed, 0 failed`.
- `codegraph sync .` -> up to date; status recorded 46 indexed files, 415 nodes, and 901
  edges, and the public training call path was inspected.

## Environment Notes

- Verification used Python 3.12.7 and PyTorch 2.11.0 CPU.
- The local `build` module was unavailable, so wheel verification used pip's offline PEP 517
  builder with the existing setuptools installation. No dependency download was required.
- The environment reports an unrelated pre-existing `~ip` distribution warning during pip
  operations; it did not affect build, installation, import, or tests.

## Known Limitations

- Built-in optics support only scalar `C=1`, single-wavelength fields in v0.1.
- Jones/vector fields, spectral fields, partial coherence, meta-atoms, distributed training,
  WebUI, and the future D2NN Skill remain out of scope.
- The automated MNIST run is an integration smoke test, not an accuracy benchmark.
- The optional torchvision-backed real-MNIST command was documented but not executed, so no
  dataset was downloaded and no long-running training result is claimed.
- CUDA behavior was not exercised because the verified PyTorch runtime is CPU-only.

## Remaining Validation Gate

Before declaring the v0.1 contract stable for release, use one real research project to test
project-local components, nontrivial training protocol needs, run comparison, and artifact
volume. OptGAN or LightGen is a candidate, but selecting and migrating that project requires a
separate OpenSpec change.
