## Context

Framework currently declares Python 3.11 in packaging, Ruff, and mypy configuration. Source syntax
already compiles with Python 3.10, but four generic timestamp sites import `datetime.UTC`, which was
added in Python 3.11. The user's research environment requires the Python 3.10 line.

This refinement changes only the supported runtime floor and equivalent standard-library calls. No
Framework API, scientific contract, architecture, timestamp format, or Run schema may change.

## Goals / Non-Goals

**Goals:**

- Make package metadata and static tools consistently target Python 3.10.
- Remove every discovered Python 3.11+ syntax or standard-library dependency from `src/` and tests.
- Prove behavior under a real Python 3.10 interpreter and retain newer-Python compatibility.
- Build a wheel and smoke-test an installed package, not only the source checkout.

**Non-Goals:**

- Change dependency families, scientific behavior, public names, or serialized data.
- Add compatibility dependencies when the Python 3.10 standard library already provides an
  equivalent API.
- Promise support below Python 3.10.

## Decisions

### Use `timezone.utc` directly

Every `from datetime import UTC, datetime` becomes
`from datetime import datetime, timezone`, and every `datetime.now(UTC)` becomes
`datetime.now(timezone.utc)`. Both produce timezone-aware UTC datetimes and the same ISO offset. A
compatibility alias was rejected because it adds indirection without preserving any public API.

### Treat Python 3.10 compilation as the syntax authority

Static pattern scanning covers known post-3.10 standard-library additions, while `compileall` under
Python 3.10 is authoritative for syntax. Ruff targets `py310`, and mypy checks with
`python_version = "3.10"`.

### Validate without mutating the research environment

Tests may run against the existing Python 3.10 environment that already contains Framework runtime
dependencies. Missing development tools and wheel installation are placed in a disposable Python
3.10 virtual environment. The current Python 3.12 environment reruns the ordinary suite to guard
newer-version compatibility.

## Risks / Trade-offs

- [Only Python 3.10.16 is installed locally, not 3.10.18] → Report the exact tested patch release;
  the code and metadata target the Python 3.10 language/API baseline shared by both patch releases.
- [Static API scans cannot enumerate every future standard-library addition] → Combine targeted
  search with actual Python 3.10 import, tests, compileall, build, and installed-wheel smoke.
- [Temporary validation tooling could pollute a research environment] → Install it only in an
  explicitly bounded disposable virtual environment and remove that directory afterward.

## Migration Plan

1. Update tool/package version declarations and UTC calls.
2. Run the compatibility scan and Python 3.10 compilation/tests.
3. Build and install a wheel in a disposable Python 3.10 environment, then import public modules.
4. Rerun the suite under the current newer Python and strict OpenSpec validation.

Rollback is a normal commit revert; persisted Runs require no migration.

## Open Questions

None. Exact Python 3.10.18 execution remains an environment availability question, not a source
contract difference from the locally available Python 3.10.16 interpreter.
