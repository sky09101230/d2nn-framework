## Why

Existing D2NN research projects run on Python 3.10, while Framework currently declares Python 3.11
and uses the 3.11-only `datetime.UTC` API. Lowering the verified runtime floor to Python 3.10 lets
those projects adopt Framework without changing their scientific environments.

## What Changes

- Declare `requires-python = ">=3.10"` and align Ruff and mypy with Python 3.10.
- Replace Python 3.11-only UTC datetime usage with `timezone.utc` while preserving serialized UTC
  timestamp behavior.
- Audit all `src/` and `tests/` code for Python 3.11+ syntax and standard-library APIs.
- Validate tests, lint, typing, compilation, package build, and installed-package imports under a
  real Python 3.10 interpreter; retain validation under the current newer interpreter.
- Do not change any public Framework API, scientific contract, architecture, or Run schema.

This change belongs to the **Framework** compatibility envelope. It adds no Research Project,
future Components, or future Skill implementation and is not a breaking Framework contract change.

## Capabilities

### New Capabilities

- `python-3-10-runtime-compatibility`: Packaging metadata, source compatibility, and validation for a
  Python 3.10 minimum runtime.

### Modified Capabilities

None. Scientific and serialized behavior remain unchanged.

## Impact

Affected files are packaging/tool configuration and generic timestamp implementation details in
Framework Core, plus compatibility tests and documentation if needed. Dependency versions are not
otherwise changed.
