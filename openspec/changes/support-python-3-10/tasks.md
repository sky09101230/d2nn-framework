## 1. Compatibility declaration and audit

- [ ] 1.1 Set package, Ruff, and mypy targets to Python 3.10
- [ ] 1.2 Scan `src/` and `tests/` for Python 3.11+ syntax and standard-library APIs
- [ ] 1.3 Add a boundary test that locks the Python 3.10 metadata/tool targets

## 2. Source compatibility

- [ ] 2.1 Replace every `datetime.UTC` use with `timezone.utc`
- [ ] 2.2 Verify timestamp values remain timezone-aware UTC strings
- [ ] 2.3 Confirm no Framework API, architecture, scientific contract, or Run schema changed

## 3. Python 3.10 validation

- [ ] 3.1 Run compileall and pytest with an installed Python 3.10 interpreter
- [ ] 3.2 Run Ruff and mypy configured for and executed by Python 3.10
- [ ] 3.3 Build a wheel, install it into a disposable Python 3.10 environment, and smoke-import public modules

## 4. Newer Python and delivery

- [ ] 4.1 Run pytest, Ruff, mypy, and compileall on the current newer Python interpreter
- [ ] 4.2 Run strict OpenSpec validation and refresh CodeGraph
- [ ] 4.3 Inspect diffs, commit logical phases, and push `refactor/pure-framework-core`
