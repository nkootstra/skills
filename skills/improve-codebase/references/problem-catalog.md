# Problem catalog

You know the ordinary shapes a bad answer to the five questions takes: a rule in several places, a hidden input, a misleading name, a dead file, a test that can't fail. This file holds what is easy to get wrong about them. An entry goes into the ledger only when its evidence holds; if a confirm step comes back empty, drop the suspicion.

The **usual fix** is a starting point. The real fix is chosen in step 5 of the workflow, once entries are grouped under a cause.

## Contents

- [Confirm before recording](#confirm-before-recording)
- [Agent instruction files](#agent-instruction-files)
- [Tests and checks](#tests-and-checks)
- [Workarounds](#workarounds)
- [What is not a finding](#what-is-not-a-finding)

## Confirm before recording

| Suspicion | Confirm |
|---|---|
| The same rule written in several places | Grep for its literal values or its key expression; the co-change list shows the copies moving together. Copies that differ in a value are the same rule with a parameter. Text that looks alike but takes different steps encodes different rules and is not a finding. |
| Two lists kept in step by hand | Find a past commit that updated one and a later fix that updated the other |
| Callers that need an order nothing enforces | Find a caller that gets it wrong, or a comment warning about it |
| Core logic that leans on a volatile detail | Compare churn: the dependency changes more often than the code depending on it |
| A type wider than the values it holds | Collect the actual values from call sites and data |
| Code nothing reaches | Grep for references across the repo, including dynamic lookups, config, templates and scripts; check a flag's value in every environment config |
| A layer that forwards without adding anything | Every method is a one-line pass-through, and no test or second implementation uses the seam today |
| An interface or option nobody needs | Count the implementations, test doubles included, or grep call sites and config files for a value other than the default |
| An error swallowed or turned into a default | Decide whether the caller can tell success from failure |

## Agent instruction files

| Shape | Confirm | Usual fix |
|---|---|---|
| An instruction file for agents (`AGENTS.md`, `CLAUDE.md`) that describes the repo: a directory tree, a "where things are" list, what each module does | Check the paths and descriptions it gives against the code; count the ones that are wrong. A correct one is still a second copy of what the names should say. | Fix the names, structure and checks that made it seem necessary, then remove the overview if the user says agents or newcomers get lost, or asks to make the repo easier for them. For any other request, and in every audit, leave it in place, correct only the paths your own changes made wrong, and make it an ASK: propose the removal and name what is wrong in it. Never write a new one. What belongs in the file is only commands, required tools and constraints the repo can't show, such as a system outside it that reads the output. |

## Tests and checks

| Shape | Confirm | Usual fix |
|---|---|---|
| A test that cannot fail | Break the code it covers (flip a condition, return a constant) and run it; it still passes | Rewrite it to assert an outcome, or delete it |
| A test tied to internals (asserts on private calls, mock call order, a snapshot of markup nobody reviews) | A refactor with no behavior change turns it red | Rewrite it against the public entry point and observable result |
| A test that swaps the repo's own modules for stand-ins, so those modules never run together | Break one of the replaced modules, or change the unit or shape of what it returns; the suite stays green because no test runs the real ones side by side | Run the real modules together and keep stand-ins only for what lies outside the repo (the network, the clock, a payment provider). If the real run shows wrong behavior, assert what the code does today and add an ASK. |
| A test that restates the implementation (computes the expected value with the same formula) | The expected value is derived, not written down | Replace the derivation with literal examples |
| A test whose result depends on the machine or the moment: the real clock, an unseeded random source, the time zone or locale, a fixed path under `/tmp`, a free port it assumes | Grep the tests for `now(`, `Date.now`, `time.Now`, `random`, `/tmp`, hard-coded ports; run the suite again with `TZ=Pacific/Kiritimati` and with another locale | Pass the clock and the seed in, give each test its own temp directory and an OS-assigned port |
| A test that waits a fixed time or retries until it passes (`sleep`, `setTimeout` before an assertion, a retry decorator or flag, a `flaky` marker) | Grep the tests for those markers; remove the wait or the retry and run the test 50 times in a loop | Wait for the event the test needs (a promise, a channel, a callback, a polled condition with a deadline); if it then fails, the cause is a race, which is a finding in its own right |
| Tests that only pass in one order or only together, because they share state (a module-level variable, a database row, an environment variable, a file) | Run the suite in random order (`go test -shuffle=on`, `jest --randomize`, `vitest --sequence.shuffle`, a random-order plugin for pytest) and run the test alone | Give each test its own setup and undo it afterwards; move shared fixtures into per-test factories |
| Checks too slow to run after every step | The baseline timings from step 2 | Report it. Speeding up the suite is its own piece of work: mark it ASK unless it is a one-line configuration fix. |

## Workarounds

A workaround gets one situation through by stepping around the normal path. It is rarely wrong where it stands, which is why it survives review. Record each one with the situation it serves:

| Kind | Looks like |
|---|---|
| Identity checks | A branch on one named customer, route, tenant or caller; an argument only one call site ever passes |
| Reaching across | A flag one module sets so that another skips part of its job; state reset by hand before calling something |
| Buying time | A delay or timer whose purpose is ordering; a re-read or retry around an operation that has no reason to fail |
| Silencing | A caught error nobody handles; a disabled test, assertion or lint rule |
| Warnings | A `// don't touch`, `// order matters` or `// keep in sync with` comment |

Then sort the workarounds by situation, across files. Three or more for one situation mean the normal path doesn't cover a case the product needs. Name what is missing (a lifecycle, an ownership rule, a shared registry, a state the type doesn't model) and make that the REDESIGN entry. A workaround with no siblings may be a real exception: LEAVE it, with a comment stating the outside fact it depends on.

## What is not a finding

- Code that is old, written in an unfashionable style, or not how you would have written it.
- A long file that is long because the thing it describes is long (a schema, a route table, a fixture).
- Similar-looking code that encodes different rules and changes independently.
- An inconsistency in an area with no commits in the window and no dependents that change.
- Missing tests, by themselves. Record the area as report-only and move on, unless a planned change needs the behavior pinned.
- Generated or vendored code (lockfiles, `vendor/`, generated clients, files marked generated). A problem there is fixed in its source or generator, or not at all.
- Formatting, import order and anything a formatter or linter fixes. That belongs to the project's tooling, not to this pass.
