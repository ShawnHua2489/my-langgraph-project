Run `make test` and `make lint` to check code quality, then fix fixable issues.

First, run the tests to ensure everything is working:

```bash
make test
```

If tests pass, run linting to check for code quality issues:

```bash
make lint
```

If linting finds formatting issues (ruff format), fix them with:

```bash
make format
```

If there are import sorting issues, fix them with:

```bash
make lint_diff  # This runs ruff check --select I --fix on changed files
```

Note: The `make lint` command includes strict mypy type checking which may show errors in test files. These are often expected in test code and may not need to be fixed unless specifically required.

After fixing formatting issues, run tests again to ensure nothing was broken:

```bash
make test
```

The goal is to have tests passing and basic linting (ruff) clean. Mypy errors in test files may be acceptable depending on project standards.