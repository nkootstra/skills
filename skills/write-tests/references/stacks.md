# Stacks

The project's own config and conventions win over this file. Use the command CI uses; these are the idioms to reach for when the project has no preference.

## Python (pytest)

- Run one test: `pytest path/to/test_file.py::test_name -x -q` (prefix with `uv run` or `poetry run` when the project uses them).
- Cases: `@pytest.mark.parametrize` with readable `ids`.
- Temp files: the `tmp_path` fixture. Env vars and attributes: `monkeypatch`, which undoes itself.
- Clock: inject it, or use the time-freezing library the project already has.
- Known bug: `@pytest.mark.xfail(strict=True, reason="...")`, so it turns red when the bug is fixed.
- Repeat and order: `pytest-repeat` (`--count 50`) and `pytest-randomly` or `pytest-random-order`, if installed; otherwise a shell loop.

## Go

- Run one test: `go test ./pkg/... -run 'TestName/subcase' -count=1`.
- Cases: a table of structs and `t.Run(tc.name, ...)`; call `t.Helper()` in helpers so failures point at the caller.
- Temp files: `t.TempDir()`. Env vars: `t.Setenv`. Cleanup: `t.Cleanup`.
- HTTP fakes: `net/http/httptest`.
- Repeat and order: `-count=50`, `-shuffle=on`. Concurrent code: `-race`.

## JavaScript and TypeScript (Vitest, Jest)

- Run one test: `vitest run path -t "name"` or `jest path -t "name"`.
- Cases: `test.each` / `it.each`.
- Clock: `vi.useFakeTimers()` / `jest.useFakeTimers()` with `setSystemTime`; restore in `afterEach`.
- Network: a request interceptor (such as MSW) at the HTTP layer, rather than mocking the client module.
- Known bug: Vitest `test.fails`.
- Order: `vitest --sequence.shuffle`, `jest --randomize`. Repeat: a shell loop.
- Always `await` or return promises from tests; an unawaited assertion passes silently.

## UI components (Testing Library and similar)

- Find elements by role and accessible name (`getByRole("button", { name: "Save" })`), then label text, then visible text.
- Act as the user does (`user-event` over firing raw events) and assert on what the user sees.
- Wait with `findBy*` or `waitFor` on a condition, never a fixed timeout.

## Rust

- Unit tests in a `#[cfg(test)] mod tests` beside the code; integration tests in `tests/`.
- Run one: `cargo test name -- --exact`. Show output: `-- --nocapture`. Shared-state suspicion: `-- --test-threads=1` to compare.
- Temp files: the `tempfile` crate if the project has it.

## Other stacks

Find the runner's equivalents of: running one test, parametrized cases, a per-test temp directory, fake time, repeat runs and random order. Write down what you used in the report.
