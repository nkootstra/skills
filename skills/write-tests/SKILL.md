---
name: write-tests
description: Write tests that fail when the code breaks and pass every time it doesn't, and fix flaky or toothless tests at their cause. Use whenever the user asks to add, write or improve tests for a function, module, endpoint, component or bug fix; says a test is flaky, intermittent, fails only in CI or only sometimes; asks whether the tests actually catch anything, why the suite stays green when the code is broken, or to review test quality; or wants mocks, stubs, fixtures or test data sorted out. Any language and test runner. Not for restructuring a codebase, setting up CI pipelines, benchmarks or load tests.
argument-hint: "[code or test to work on]"
metadata:
  author: Niels Kootstra
  version: "1.0.0"
---

# Write tests

A test is worth its upkeep when it does two things: it fails when the behavior it names breaks, and it passes every time the behavior is intact. A test that misses the first is decoration; a test that misses the second teaches people to ignore red. Coverage numbers measure neither, so they never decide when the work is done.

Three rules govern everything below:
- **Test what a caller can observe.** Inputs go in through the public entry point (a function, an endpoint, a rendered screen) and the assertion is on what comes out or what changed. Private calls, call order and internal state are not behavior.
- **Prove each test can fail.** Break the code it covers, watch it go red, restore the code. A test you have never seen fail is unproven.
- **Never make red go away by weakening the check.** Don't change an expected value to match the output, delete or skip a failing test, add a `sleep` or a retry, or catch the error the test exposes. Find out why it fails.

## Reference files

- When choosing what to test, where stand-ins are allowed, and how to build test data, load [test-design.md](references/test-design.md).
- When a test fails only sometimes, only in CI, or only next to other tests, load [flaky-tests.md](references/flaky-tests.md).
- When judging existing tests or a whole suite, load [judging-tests.md](references/judging-tests.md): the experiments and what each result means.
- When writing in a specific stack, load [stacks.md](references/stacks.md) for the runner's idioms and the flags for repeat runs and random order.

## 1. Name the job

Pick one from the request: **write** tests for code that exists or is changing, **fix** a test that fails or flakes, or **judge** tests the user already has. A bug report is a write job that starts with a failing test reproducing the bug. A judge job changes nothing unless the user asked for fixes too.

## 2. Learn how the project tests

Find the runner, the command CI uses (CI config first, then scripts and manifests), where tests live, how they are named, and the helpers, fixtures and factories that already exist. Run the tests for the area in scope and write down the command, the result and the time. Failures that exist before you start are pre-existing: report them, don't fix them in passing and don't blame them on your work later. Follow the project's conventions over the habits in the reference files.

## 3. Decide what to test

List the behaviors before writing a line, from the outside in: the main path, the edges the input allows (empty, one, many, the limits, invalid), and each way it can fail that a caller would see. For a bug, the first test reproduces the reported failure through the same entry point the user hit. Pick the lowest level that still exercises the real behavior; drop to a lower one only when a higher one would be slow or need stand-ins for the repo's own code. test-design.md has the rules for stand-ins and data.

## 4. Write

One behavior per test, named for that behavior, readable top to bottom without opening a helper. Expected values are literals written down, not computed with the code's own formula. Each test builds its own few values where the reader can see them, and nothing in them varies between runs: a set seed, a set clock, its own temp directory. Reuse the project's factories and fixtures instead of building new ones, and add a new one only when three tests would repeat the same setup.

## 5. Prove it

For each new or changed test:
1. Run it and see it pass. A test for a bug must fail before the fix and pass after it.
2. Break the code it covers in the way the test claims to catch (flip a condition, return a constant, drop a call), run it, see it fail with a message that points at the cause, then undo your edit by hand (never with `git checkout` or `git stash`, which would also take the user's uncommitted work). Use a mutation tool when the project has one.
3. Run it 20 times in a loop and once in random order with its neighbours (stacks.md has the flags). Any failure is a flake to fix now, not later.
4. Run the area's suite again and compare it with step 2.

When a test exposes a bug in code the user didn't ask you to change, don't write the wrong output in as expected and don't fix the code silently. Keep the test asserting correct behavior, mark it as a known failure with the runner's strict marker (pytest `xfail(strict=True)`, Vitest `test.fails`) and a reason, and report the bug. Fix it only if the user asked for that.

## 6. Report

End with a short report: the tests added or changed and the behavior each covers, the break you made to prove each one and whether it went red, the commands you ran with their exit codes, bugs the tests found, and anything you could not verify. For a flake, name the cause with the evidence that confirmed it, or the guesses you ruled out if you stopped. A check you didn't run is "not run", never "passed".

## Companion skills

- **improve-codebase**: hand off when tests are hard to write because of the code's structure (hidden inputs, a module you can't call without ten others, logic buried in a handler), or when the user wants the codebase cleaned up rather than its tests.
