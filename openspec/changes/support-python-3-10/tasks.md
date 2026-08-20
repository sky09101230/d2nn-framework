## 1. Compatibility declaration and audit

- [x] 1.1 Set package, Ruff, and mypy targets to Python 3.10
- [x] 1.2 Scan `src/` and `tests/` for Python 3.11+ syntax and standard-library APIs
- [x] 1.3 Add a boundary test that locks the Python 3.10 metadata/tool targets

## 2. Source compatibility

- [x] 2.1 Replace every `datetime.UTC` use with `timezone.utc`
- [x] 2.2 Verify timestamp values remain timezone-aware UTC strings
- [x] 2.3 Confirm no Framework API, architecture, scientific contract, or Run schema changed

## 3. Python 3.10 validation

- [x] 3.1 Run compileall and pytest with an installed Python 3.10 interpreter
- [x] 3.2 Run Ruff and mypy configured for and executed by Python 3.10
- [x] 3.3 Build a wheel, install it into a disposable Python 3.10 environment, and smoke-import public modules

## 4. Newer Python and delivery

- [x] 4.1 Run pytest, Ruff, mypy, and compileall on the current newer Python interpreter
- [x] 4.2 Run strict OpenSpec validation and refresh CodeGraph
- [x] 4.3 Inspect diffs, commit logical phases, and push `refactor/pure-framework-core`
