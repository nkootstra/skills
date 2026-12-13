# Flaky tests

A flaky test passes and fails on the same code. Every flake has a cause; the job is to find it, not to make the test stop complaining. A wait, a retry, a skip or a quarantine hides the cause and leaves it in place, often in the product as well as the test.

## 1. Measure it

Reproduce before guessing. Record each result as failures out of runs.

1. Run the test alone 50 times in a loop (stacks.md has the repeat flags; a shell loop works anywhere: `for i in $(seq 50); do <cmd> || echo FAIL; done`).
2. Run its file 20 times, then the whole suite in random order a few times.
3. If it fails only in CI, run it the way CI does: the same command, parallelism, environment variables, time zone, and under load (more workers than cores).

The pattern points at the cause:

| It fails | Look first at |
|---|---|
| Alone, now and then | Timing, randomness, the clock |
| Only with other tests, or only in some orders | Shared state or a leftover from another test |
| Only in CI or only in parallel | Ports, temp paths, resources, CPU-bound timing, the time zone |
| Near midnight, month end or on some dates | Date handling |
| Never locally | Environment differences: env vars, locale, file system case sensitivity, installed versions |

## 2. Find the cause

| Cause | Confirm | Fix |
|---|---|---|
| A fixed wait (`sleep`, a timeout before an assertion) | Shorten the wait and it fails more; lengthen it and it fails less | Wait for the event: await the promise, read the channel, poll the condition with a deadline |
| An async operation not awaited | Add logging at the end of the operation; it prints after the assertion | Await it, or return the promise to the runner |
| Shared state (module variable, singleton, cache, DB row, env var, global mock) | Runs green alone, red after a specific other test; bisect the order to find it | Set up and undo per test; reset the module or the global in teardown |
| The real clock | Freeze the clock at the failing instant and it fails every time | Inject the clock or use fake timers |
| Unseeded randomness | Log the seed; rerunning with the failing seed fails every time | Seed it, and print the seed on failure |
| Iteration order of a map, set or directory listing | The order differs between runs | Sort before comparing, or compare as sets |
| A race in the code | Fails more with more parallelism or a race detector reports it | It is a bug in the product: report it with the reproduction, fix it if the user asked |
| A port or a path in use | The error names the address or file | Ask the OS for port 0; use a per-test temp directory |
| The network or a real external service | Fails without network access or when the service is slow | Replace the service with a fake (test-design.md) |
| Float comparison | Fails by a tiny difference | Compare with a tolerance, or compute in integers |

Change one thing at a time and measure again with the same loop. A fix is confirmed when the loop that failed before now passes every run: 0 failures in at least 100 runs for a test that failed 1 in 20.

## 3. Stop after three guesses

If three guesses at the cause are each disproved by measurement, stop. Report the failure rate, the conditions under which it fails, each guess and the evidence against it, and the next guess you would try. Don't disable the test yourself. If it blocks other work, say so, and let the user decide whether to quarantine it.
