# The ledger

The ledger is the working record: every finding, what was decided about it and what happened. It survives context compaction and it becomes the report. Keep it in a scratch file outside the repo, or in the PR description; don't commit it unless the user asks.

## Contents

- [Entry format](#entry-format)
- [Dispositions](#dispositions)
- [Closing an entry](#closing-an-entry)
- [Grouping under a cause](#grouping-under-a-cause)
- [Ranking](#ranking)
- [Report template](#report-template)

## Entry format

One line per finding:

```md
- [Q2] `billing/export.py:88` reads `settings.CURRENT_TENANT`, set by the request middleware. Evidence: 3 tests patch the global; `export.py` and `middleware.py` co-change in 6 of 9 commits with no import between them.
```

- **Tag**: the question it fails (`Q1` to `Q5`), or `W` for a workaround.
- **Location**: `path:line`. For something spread out, the worst site plus a count ("and 11 more, `git grep -n 'status =='`").
- **What**: one sentence in terms of the code, with no verdict words ("messy", "bad", "smelly").
- **Evidence**: a number or a command result someone else can reproduce.

## Dispositions

| Disposition | Use when | Then |
|---|---|---|
| **FIX** | The change is local, mechanical and covered by a check | Do it in rank order |
| **REDESIGN** | The entry shares a cause with others | Move it under the cause it belongs to; the cause gets the rank |
| **LEAVE** | The area has no commits in the window, nothing that changes depends on it and nothing in the plan touches it; or the fix touches more than it saves; or it is a real exception | Write the reason in five words or so. An unexplained LEAVE reads as an oversight. |
| **ASK** | The fix changes observable behavior (other than a mistake the user reported), a public or published interface, a stored data shape, a wire format, or adds, removes or upgrades a dependency | Write the decision the user has to make and what each answer costs. Carry on with the rest. |

Tests for the boundary cases:

- A mistake the request itself reports is FIX in each place that passes the test in safe-changes.md. Elsewhere it is ASK.
- Any other bug found on the way is ASK, not FIX, even when the correct behavior looks obvious. Someone may depend on the current behavior. Put the reproduction in the report: the input, what happens, and what you expected.
- Exported symbols of a library, HTTP routes, CLI flags, database columns, event names and config keys are public. Inside an application, a module's exports are internal as long as every caller is in the repo: check with grep before treating one as free to change.
- Deleting code is FIX only when the confirm step in the problem catalog found no reference, including dynamic ones. Otherwise ASK.
- When choosing between FIX and LEAVE on thin evidence about an area you have no other reason to open, LEAVE. A wrong LEAVE costs nothing new; a wrong FIX costs a review and a risk.
- That does not apply inside files the plan already changes. There the review and the risk are already being paid, so a confirmed finding with a mechanical fix is FIX. "These lines themselves rarely change" is not a reason to keep three copies of a rule in three files you are editing anyway.
- Copies that differ on purpose are still copies. When the difference is a value (a divisor, a rate, a limit), the rule is one function and the value is its parameter: FIX. When the steps themselves differ, they are different rules: LEAVE, and say which step differs.

## Grouping under a cause

After the first pass, sort entries by the requirement or the piece of knowledge they concern, not by file or by question. Signs that entries share a cause:

- They mention the same value, field or concept ("status", "tenant", "the current locale").
- Their files co-change.
- Fixing one alone would make another worse, or would have to be redone when the other is fixed.
- They are workarounds for the same situation.

Name the cause as a missing or misplaced thing: "no single owner for X", "the state of Y isn't modeled", "Z is decided in three layers". Then write the fix as the design you would pick today, with the current requirements in hand. Test the candidate fix before adopting it:

1. Does each entry under it go away, or does one need its own workaround afterwards? An entry that still needs one belongs to another cause.
2. Does it introduce a new shape from the catalog (a pass-through layer, an option nobody sets, an interface with one implementation)?
3. Can it be reached in steps that each keep the checks green (safe-changes.md)? If not, shrink it.

Entries with no shared cause stay as single FIX items.

## Closing an entry

An entry is done when its evidence no longer reproduces, not when the commit has landed. Rerun it after each group's commits and write the new number next to the old one (`14 sites -> 0`). If the number has not moved, finish the entry, or change its disposition and write why.

For each cause you remove, or plan to remove in an audit, name the check that would notice it coming back: a compiler setting, a lint rule or a test, with its exact name. If no existing check covers it, propose one in the report and leave the project's tooling as it is: switching on a rule is the user's decision, because it can fail code outside the scope. A test that pins behavior can be added as usual.

## Ranking

Score each group: **commits to its files in the window × entries it resolves**. Move a group up when a later group's fix depends on it, and down one place when no check covers its files. Write the score and any adjustment next to each group, so the order can be questioned.

## Report template

```md
## What this was
Scope, mode (audit or improve), branch, and the five-line map.
Optional passes: name all three (comments, tests, bug fixes) and say for each whether it ran, was declined, or went unanswered.

## Checks after the last commit
One sentence per check from step 2, with its result: "All 19 tests pass after the last commit", "The type check passes". Say it even when nothing changed since the baseline.

## What changed
One line per commit, in order: the cause it addressed and the entries it closed. For a corrected mistake, name each output that changed, from what to what.

## Numbers
| | Before | After |
|---|---|---|
| Tests | 212 pass, 3 pre-existing failures | 219 pass, same 3 failures |
| Type check / lint / build | pass / 14 warnings / pass | pass / 9 warnings / pass |
| Sites comparing `status` | 14 | 2 |
| Edges against the intended direction | 6 | 1 |
| Files a status change touches | 5 | 1 |

Report only numbers you measured. Leave a cell out when you have no measurement for it.

## Keeping it fixed
One line per cause removed: the check that would catch it coming back, and whether it exists already, was added (tests only) or is proposed.

## Decisions for you
Each ASK: what was found, the options, what each costs, and where the evidence is.

## Left as is
Each LEAVE with its reason.

## Not verified
Areas with no checks, commands that could not be run, behavior confirmed only by reading.
```

In audit mode, replace "What changed" with the ranked plan, drop the After column, and write "Keeping it fixed" as proposals for the causes the plan removes.

Keep facts and judgment apart. "`export.py` reads a global that three tests patch" is a fact. "This makes export hard to test" is a judgment; say it in its own sentence, after the fact it rests on.
