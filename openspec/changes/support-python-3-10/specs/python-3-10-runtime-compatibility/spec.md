## ADDED Requirements

### Requirement: Python 3.10 minimum runtime
Framework packaging SHALL declare Python 3.10 as the minimum supported interpreter, and Ruff and
mypy SHALL analyze against the same Python 3.10 target.

#### Scenario: Installing on a Python 3.10 project
- **WHEN** a project uses a supported Python 3.10 interpreter
- **THEN** package metadata accepts installation and static tooling does not assume Python 3.11

### Requirement: Python 3.10 source compatibility
All Python files under `src/` and `tests/` SHALL parse and compile on Python 3.10 and SHALL NOT depend
on Python 3.11+ standard-library APIs.

#### Scenario: Creating a UTC timestamp
- **WHEN** Framework records metric, artifact, Run, or store timestamps on Python 3.10
- **THEN** it creates a timezone-aware UTC value without importing `datetime.UTC`

### Requirement: Compatibility does not change contracts
The Python 3.10 refinement SHALL preserve public Framework APIs, architecture, scientific contracts,
and serialized Run behavior.

#### Scenario: Running existing dummy contract tests
- **WHEN** the complete dummy-only suite runs under Python 3.10
- **THEN** all existing contract assertions pass without version-specific alternatives

### Requirement: Built package validation
The Python 3.10 acceptance check SHALL build an installable distribution, install it outside the
source checkout, and import the public package with its runtime dependencies available.

#### Scenario: Importing an installed wheel
- **WHEN** a wheel built from the repository is installed into a disposable Python 3.10 environment
- **THEN** `d2nn` and its public subpackages import successfully

### Requirement: Newer Python remains supported
The compatibility refinement SHALL NOT introduce Python 3.10-specific behavior that prevents the
same suite from running on a supported Python 3.11+ interpreter.

#### Scenario: Running on the current development interpreter
- **WHEN** validation runs on the current newer Python interpreter
- **THEN** tests, lint, typing, and compilation continue to pass
