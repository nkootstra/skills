# Judging tests

Reading a test says what it intends; running experiments on it says what it does. Judge with experiments.

## The experiments

1. **Break it.** Make a change the test should catch. Flip a condition, return a constant or swap two arguments. If the test covers a write, skip the write but keep the success response. For example, return 200 without saving. Run the test. It should fail. Undo your edit by hand, never with `git checkout` or `git stash`.
2. **Break what it replaced.** For each of the repo's own modules the test swaps for a stand-in, break that module or change the shape or unit of what it returns. Some test should fail. If none does, nothing checks that the two modules agree.
3. **Restructure without changing behavior.** Rename a private function, inline a helper, reorder independent statements. The test should stay green.
4. **Repeat it.** Run it 20 times and once in random order. It should give the same result each time.

For a large suite, run the experiments on the tests that cover the code that changes most (`git log --since="12 months ago" --name-only` counted per file), and say which part you sampled.

## What the results mean

| Result | Problem | Fix |
|---|---|---|
| Green after experiment 1 | The test has no assertion, accepts any output or checks only a mock or a success response. | Assert on the promised result. For a write, read the saved value back through the public interface. If another test already covers the behavior, flag the duplicate. |
| Green after experiment 2 | The repo's modules are only ever tested against stand-ins | Add a test that runs the real modules together; keep stand-ins only for what is outside the repo |
| Red after experiment 3 | It watches internals: private calls, call order, markup snapshots | Rewrite it against the public entry point and what a caller sees |
| Different results in experiment 4 | It is flaky | Load flaky-tests.md |
| The expected value is computed with the code's own formula | It moves with the code and passes whatever the formula is | Replace it with literal examples worked out by hand |
| It is skipped or marked as expected to fail | Something was broken once | `git blame` for why; re-enable it if it passes, delete it if the behavior is gone, otherwise report it |
| Same inputs and assertions as another test | Duplication | Keep the one closer to the public entry point |

## Reporting a judgement

For each test judged: its name, the experiments run, the result, and the fix. Before suggesting an input or expected value for a better test, run it against the correct code and the broken version: it should pass on one and fail on the other. Work out arithmetic with the interpreter, not in your head. Summarise as counts: tests judged, tests that caught every break, tests that missed one, flaky tests. Deleting a test needs the same proof as deleting code: name the test that still covers the behavior, or show the behavior is gone.
