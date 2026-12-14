# Tests

```
tests/
  conftest.py    shared support (TESTS_DIR, REPO_ROOT, the synthetic phonopy tree)
  module/        tests needing only the httk distributions this repository declares
  integration/   tests needing further httk-* distributions
```

Tests may depend only on the httk distributions this repository declares, directly or
through its `dev`/`ci` extras; for *httk-workflow-phonopy* that is itself, *httk-core*,
*httk-workflow*, *httk-workflow-vasp*, *httk-atomistic* and *httk-analyse*. Tests needing
more (*httk-store*, ...) go in `tests/integration/` and import those distributions
unconditionally, without `importorskip`. New integration tests of combined modules go in
the module they test.

- `make test`: the module tests (`make ci` runs them with the extended profile, as GitHub CI does).
- `make test-integration`: the integration tests; needs the sibling modules installed.
- `make ci-all`: `make ci`, then the integration tests.

`tools/check_test_layout.py` enforces the layout; `make lint` runs it.
