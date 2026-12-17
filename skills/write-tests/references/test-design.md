# Test design

## What to test

Start from the caller. For each entry point in scope, write down what it promises: given this input, this output or this change, or this error. Each promise is one test.

For each change, ask what must stay true. Updating a name must preserve the email address. A rejected update must leave the profile unchanged. Read the profile back through the public interface. The response can echo the input even when nothing was saved.

Add edges where the code branches or the input space has a seam:

| Input or situation | Cases worth one test each |
|---|---|
| Collections | empty, one item, many, duplicates, order that matters |
| Numbers | zero, negative, the limits, just past the limits, rounding at .5 |
| Strings | empty, whitespace only, non-ASCII, very long, the delimiter the code splits on |
| Optional or nullable fields | missing, present but empty, present |
| Time | the boundary the code cares about (midnight, month end, a leap day, a DST change) |
| External calls | success, a timeout, an error response, a malformed body |
| Permissions | allowed, denied, unauthenticated |

Skip a case when it can't change what the code does. Two tests that differ only in a value that takes the same path add maintenance, not safety; group such values in one parametrized test instead.

## Choosing the level

Use the lowest level that still runs the real behavior:
- A pure function with real logic: a unit test.
- Several of the repo's modules that must agree on units, shapes or order: a test that runs them together. Testing each alone with the others replaced proves nothing about their agreement.
- An HTTP handler: call it through the framework's test client, not by calling the handler function with a hand-built request.
- A UI component: render it and act as the user does, finding elements by role and accessible name, not by class names or test ids, unless the project already standardised on test ids.
- A flow across services or a browser: an end-to-end test, kept to the few paths that matter most, because they are the slowest and the flakiest.

## Stand-ins

Replace only what lies outside the repo or outside the test's control:

| Replace | With |
|---|---|
| Network calls to third parties | A fake server (a local HTTP server, the framework's request interceptor) that returns recorded responses |
| The clock | An injected clock or the runner's fake timers, set to a fixed instant |
| Randomness | A seeded generator passed in |
| Paid, slow or rate-limited services (payments, email, SMS) | An in-memory fake that records what was sent |
| The file system | A real temp directory per test, not a mock of the file API |

Don't replace the repo's own modules: run the real ones. A database whose schema the repo owns counts as the repo's own: use the real engine the project already runs in tests (a container, a local instance, a transaction rolled back per test). Use an in-memory substitute for it only when the project already does and its dialect matches.

Prefer a fake (a small working implementation) to a mock that scripts each call. A mock asserting "called once with X" breaks on every refactor and passes when X is wrong in the same way the code is.

## Test data

- Build the data in the test or with a factory call that names only the fields this test cares about; defaults fill the rest.
- Write values that make failures readable: `"alice@example.com"`, not `"test1"`; `1999` cents, not `100`, so a units mistake shows.
- Fix everything that varies between runs: the seed, the clock, the time zone, the locale.
- Give each test its own temp directory and its own port (ask the OS for port 0). Clean up in the runner's teardown, which runs even when the test fails.
- A test reads only data it created itself, so it passes alone, first, last or in parallel.
- Keep golden files and snapshots small and reviewed. A snapshot nobody reads gets updated on every failure, and then it asserts nothing.

## Naming

Name the test for the behavior, in the project's style: `rejects an expired coupon`, `test_rounds_half_up_to_cents`, `TestParse/empty_input_returns_error`. When it fails, the name alone should tell the reader what broke.
