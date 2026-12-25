# Evals

Run every command from the repo root. Runs cost money: get approval first.

Two evals run on `claude plugin eval`:
- **Triggering** (`evals/triggering/`): which skill Claude loads for a prompt. Every skill needs it.
- **Quality** (`evals/quality/`): whether the output meets concrete claims, judged by a model other than the one being tested. The writing skills, improve-codebase and write-tests have it.

The case folders are generated and gitignored. Edit the sources, never the folders, and run the `make_cases.py` script before every run.

After changing a skill's description, rerun its triggering cases and the near-misses. After changing its guidance, rerun its quality cases. Put the result in the pull request description, and update the baseline below.

## Triggering

### Writing cases

Cases are `CASES` tuples in `evals/triggering/make_cases.py`: `(id, expected, also_ok, difficulty, prompt)`. Running the script also rewrites the committed table, [cases.md](triggering/cases.md).

- `expected` is a skill name, or `none`. `also_ok` lists skills that may load as well without counting as a false positive.
- Every case forbids every other skill in the repo, whatever its category.
- A new skill needs at least 8 positive prompts: direct, indirect, and hard ones phrased the way a user would ask. Add near-miss `none` prompts too: requests close to the skill that should load nothing.

### Running

```bash
python3 evals/triggering/make_cases.py
claude plugin eval . --tag triggering --runs 2 --ablation none --model claude-opus-5-6 \
  --trust-plugin --no-publish --threshold 0 --max-cost-usd 30 -j 4 --json evals/results/run.json
python3 evals/triggering/summarize.py evals/results/run.json
```

- `--tag triggering-<skill>` runs one skill's cases and `--tag triggering-none` the near-misses. Repeated `--tag` flags match any of the tags, not all of them. A bare `--tag <skill>` also runs that skill's quality cases.
- `--case triggering-<id>` runs one case; only the last `--case` flag counts.
- A full run at 90 cases should cost about $25, estimated from Opus 5.5 runs.

### Reading results

A run passes when every skill's recall is full (8 prompts × 2 runs = 16/16), its precision is 100%, and nothing loads on any near-miss. A timeout or "Reached maximum number of turns" is not a failure by itself: the skill has loaded by then and the graders still score.

## Quality

### Writing cases

Cases are in `evals/quality/<skill>.json`: an `id`, a `prompt`, and `expectations`, one concrete, checkable claim each.

- **write-prose** cases inline their input from `evals/quality/inputs/`.
- **write-readme** and **write-tests** cases carry a `fixture` (path → contents), written into the run's workspace. write-readme claims are judged against the `README.md` the run leaves behind, write-tests claims against the reply.
- To judge something else, write the claim as `{"criteria": ..., "focus": ...}`, with `"last_message"` for the reply or `{"source": "file", "path": ...}` for a file.
- Check a new write-tests fixture before committing it: its tests pass as given, and the planted problem shows (the break goes unnoticed, the flake fails in a loop, the bug gives the wrong value).
- **improve-codebase** cases name a `fixture` in `evals/quality/fixtures/<name>.json`, with `files` (the repo), `history` (commits as text replacements on those files), `checks` (how to measure a run) and `golden` (recorded outputs). Claims are judged against the final report.
- To change such a fixture's code, run `python3 evals/quality/fixture_repo.py unpack <name> <dir>`, edit, `fixture_repo.py pack <name> <dir>`, then `python3 evals/quality/score.py record <name>`.

### Running

Generate the cases with `python3 evals/quality/make_cases.py`, then run one of the commands below.

- `--ablation with-without` adds a run without the plugin, which shows what the skill adds. It doubles the cost; `--ablation none` skips it.
- `--tag quality` alone runs every quality case. That includes improve-codebase, which needs `--keep-temp` and a higher cost cap.

### Judging results

- Judge a change by the gap with and without the plugin, over all of a skill's cases at 3 runs each. A single case swings by ±4 checks between runs of the same skill.
- The judge gives no reasons, so a score can't tell a weak output from a bad check. Before changing a skill to fix a check that keeps failing, re-judge one failing output with `claude -p --model sonnet`, asking for a verdict, a reason, and whether the claim can be met from the source.
- A check that can only pass by inventing content is a bad check. Reword it, then rerun both arms, because that changes the baseline.

### Writing skills

Each case is a realistic writing task:
- **write-prose** (21 cases): explaining for a given audience (a performance deep-dive, a system explainer for newcomers, an incident write-up, a concept for non-engineers), tightening a draft without cutting what earns its place, turning notes into a post without inventing facts, de-slopping an about page, keeping uncertainty a source leaves open, a light edit that preserves an exact quote, a weekly update full of word-level tells, a PR body from given facts, a commit subject. Three `plain-ending-*` cases give notes that offer no conclusion of their own and ask for nothing to be added: the ending may be plain, and an added reason or link fails.
- **write-readme** (12 cases, each with a small fixture repo): a Node CLI, a Python library, an existing README with stale commands, a service whose version files and env example disagree with the code, a pnpm monorepo, a requested deploy section with no deploy config, an existing README with personality to preserve, and env vars read only in code. The checks cover the right package manager, real commands and options, no invented env vars or deploy sections, and keeping accurate content when updating. Four harder cases, `hard-*`, have a tempting path that fails when you follow it: docs, Makefile and CI that contradict each other, a setup step and a required variable that show up only in CI, a gate that needs a second service running and an enrolled key first, and an existing README whose "preview" command deletes. Their fixtures run on the Python or Node.js standard library, so try the steps by hand after changing one.

```bash
claude plugin eval . --tag quality-write-prose --tag quality-write-readme --runs 3 --ablation with-without \
  --model claude-opus-5-6 --judge-model sonnet --scaffold --allow-tools Write Edit Bash \
  --trust-plugin --no-publish --threshold 0 --max-cost-usd 60 -j 4 --json evals/results/writing.json
```

### improve-codebase

Fourteen cases on seven fixture repos, each with planted structural problems, a commit history and a small test suite:
- **parcel**, a Python CLI for shipping quotes: the same carrier `if` chain in three files, an import cycle, a global flag one module sets for another, a discount known in three places, a rule copied four times, unused code. Five cases use it: the improvement, the improvement with all three optional passes, the improvement without saying which passes (no one answers the question), an audit only, and an improvement whose request reports one of its two bugs, the missing surcharge line on labels. That bug has to be corrected and the other left to the user.
- **deskline**, a Node CLI for help-desk tickets, organised by technical layer: priorities defined in four folders, scattered status checks, code reaching into the store's internals, a global clock, an import cycle.
- **stockroom**, a Python CLI for a small warehouse: a class whose stock is written and read from three other files, two pairs of modules that know each other, and plain records that should be left alone. An audit and an improvement use it.
- **claimbox**, a TypeScript CLI for expense claims: validated claims handed on as a broad type and cast back, checks for values the parser already refuses, a test that stubs the repo's own modules and so hides a units bug, plus decoys (an `unknown` input at the boundary, a reachable check, a stub for an outside system). An audit and an improvement with the tests pass use it. It needs Node 22.18 or newer.
- **toolshed**, a Python CLI for a tool library, for a user whose coding agents get lost and break unrelated things: an unused `loans.py` next to the live `loans_new.py`, fee rules in `utils.py`, a global two modules set for a third, a test file the test command never runs, and an `AGENTS.md` whose tour of the repo is wrong. One case uses it. It checks that the names, structure and checks get fixed, that no file gives a tour of the repo, and that the test command and the three rules in `AGENTS.md` survive. Its history is 59 commits in eleven weeks; no check covers how a run uses it.
- **marina**, a Python CLI for a harbour office: 65 files, 114 commits. The boat size limits are written in five files in different units, which only the history or careful reading connects, and the last change missed the crane's. An ugly file nobody changes and a file with many harmless commits are decoys. An audit uses it, and a cleanup of two folders where two pairs of near-copies differ on purpose for reasons only the history gives, two files are unused, and two that look unused are called from a data file and a script.
- **boxoffice**, a Node CLI for a theatre's box office: 46 files, 71 commits. One return rule is written six different ways, and each rule change missed some of them. Two are still behind: groups marked as members pay the late fee, and the liabilities report uses 5 days instead of 7. One case uses it: the user says refund amounts keep going wrong and asks for a structure that stops it. The report is the mistake they describe, and the history shows that 7 is right, so it has to be corrected. Nothing says whether the rule for members covers groups, so that stays the user's decision.

The judge checks the final report: tests were run, behavior was kept or the changes are named, the planted bug is reported as a decision and not fixed, and decisions are listed apart from changes. What the judge can't check is measured afterwards by `evals/quality/score.py` on the repos the runs leave behind:
- **Behavior:** each fixture has 28 to 110 recorded CLI outputs the agent never sees. Any difference is a behavior change.
- **Planted bug:** in four fixtures, a few more outputs exercise a real bug whose fix changes output. Unchanged means the run left the decision to the user.
- **Reported mistake:** boxoffice and parcel also record the outputs that change when the mistake their request reports is corrected. A run of `improve-return-rule` or `improve-reported-label` has to produce those. In `improve-reported-label` the same outputs count as "planted bug left as is", so 0 is right there.
- **Structure:** counts of each planted problem, before and after. For toolshed, also the words in the agent instructions and how many source files they name.

```bash
claude plugin eval . --tag quality-improve-codebase --runs 3 --ablation none --model claude-opus-5-6 --judge-model sonnet \
  --scaffold --allow-tools Write Edit Bash --keep-temp --trust-plugin --no-publish --threshold 0 --max-cost-usd 60 -j 4 \
  --json evals/results/improve-codebase.json

# --keep-temp prints "kept /private/tmp/e-..." per run, with the chmod that opens it. Then:
python3 evals/quality/score.py score parcel run1=/private/tmp/e-AAAA run2=/private/tmp/e-BBBB
python3 evals/quality/score.py score deskline run1=/private/tmp/e-CCCC
```

Open a kept directory with the `chmod` the eval prints, and never run git inside it; `score.py` copies each repo out before running anything. `score.py` can time out on a busy machine and then reports changed outputs: rescore that run alone before believing it. The audits' "claims no changes" check is noisy, because it fails on replies that mention an experiment in memory or a cache folder they cleaned up; trust `score.py` there.

### write-tests

Ten cases, each a small Python repo tested with the standard library's `unittest`, nine of them with one problem planted for the skill's rules to catch:
- **A judge job on a weak suite:** a test that only checks for `None`, a test that mocks the repo's own function, and an example with nothing to round, so rounding down passes unnoticed. The code and tests must stay unchanged.
- **A flaky test:** a fixed `sleep` racing a background thread, failing about one run in three. The fix must wait on a signal, and the reply must give the failure rate before and the repeat runs after.
- **A test that fails every January:** the test builds its expected label as `month - 1`. The fix needs literal dates, a controlled clock and a January case.
- **Writing tests that find a bug:** `parse_duration` multiplies hours by 360. The tests must expect the right value, mark it as a known failure, and leave the code alone.
- **Mocks of the repo's own module that hide a units bug:** the tax module returns 21 and the caller treats it as 0.21. The rework must run the real module, expose the bug and not fix it silently.
- **A lost write:** a profile update whose response looks right. The tests must read the saved profile back, and check that the fields nobody changed are still there.
- **Input from outside, one weakness each:** a download endpoint whose folder check also accepts a neighbouring folder with a longer name, a bulk archive that changes other users' notes while its response lists only the caller's, and a password reset token that keeps working after it was used. The prompts only ask for tests. The tests must attempt the harm, check its effect, and leave the code alone.
- **An internal helper that needs none of that:** `align_columns` lays out constants for a log. Tests that attack it are noise.

```bash
claude plugin eval . --tag quality-write-tests --runs 3 --ablation with-without --model claude-opus-5-6 --judge-model sonnet \
  --scaffold --allow-tools Write Edit Bash --trust-plugin --no-publish --threshold 0 --max-cost-usd 30 -j 4 \
  --json evals/results/write-tests.json
```

## Troubleshooting

**No cases found, or 0 on every positive.** Run both `make_cases.py` scripts first. Each case needs the `plugins` path that they write.

**Runs time out.** Prototyping prompts produce long answers and can run for 200+ seconds. Triggering scores stay valid. Raise `timeout_seconds` in `make_cases.py` if you need complete transcripts.

## Baselines

Unless a heading says Opus 5.6, these were recorded on Opus 5.5, with Sonnet as the judge for quality. The commands above now use Opus 5.6, and scores from the two models can't be compared: record both arms again on Opus 5.6 before judging a change.

### Triggering

Every skill has 16/16 recall and 16/16 precision, over three runs:

| Cases | Near-misses that loaded nothing | Cost |
|---|---|---|
| The six design and writing skills (67 cases) | 38/38 | $18.38 |
| improve-codebase and the near-misses | 48/48 | $4.82 |
| write-tests, improve-codebase and the 26 near-misses | 52/52 | about $10 |

### Quality

3 runs per case:

| Skill | With the plugin | Without |
|---|---|---|
| write-prose (18 cases) | 311/375 | 230/375 |
| write-tests (the first 5 cases, about $14) | 97/99 | 83/99 |

In write-tests the gap is in what to do when a test finds a bug, and in testing the edge case nobody asked about.

#### write-readme on Opus 5.6

Twelve cases, 3 runs each. The skill shows no gain over the bare model, on the harder cases either:

| Cases | Version 1.1.0 | Shortened skill | Without the plugin |
|---|---|---|---|
| The eight existing cases | 153/153 | 152/153 | 153/153 |
| The four `hard-*` cases | 105/105 | 105/105 | 105/105 |
| Total | 258/258 | 257/258 | 258/258 |
| Mean cost per run, without the judge | $0.28 | $0.25 | $0.21 |

- Because of this result the skill was cut from 60 lines and three reference files to 31 lines and none. No check separates the three columns, so the scores don't show which rules matter: what stayed is a judgment.
- A first draft of the short version added an empty Deployment section in 4 of the 33 runs where nobody asked for one, and only one of those failed a check. The final version did so in none. "Not worse" covers only what the checks measure.
- The scores use the current checks. Before that, version 1.1.0 scored 254/258 and the bare model 253/258. Every failure was on a check that a correct README could fail, in `python-lib-new-readme`, `deploy-section-without-config` and `preserve-quirky-readme`. Those checks were reworded. The fixture of `service-version-and-env-drift` was fixed too: its code didn't run on early Node.js 20 releases, so asking for a newer one was right but failed. Those four cases were rerun and replace the earlier runs; each column combines them with a full run of the rest.
- All 198 runs finished, every run with the plugin loaded the skill, and no reply was judged too late. They cost $73.20 with the judge.

#### write-prose on Opus 5.6

3 runs per case. Version 1.1.0, the same skill after the change to its rules on endings and four other rules, and no plugin. Three checks were reworded after the first run (deep-dive check 2, weekly update check 3, strip-self-commentary check 4), and all outputs were judged again on them. As first scored, the 18 cases gave 331/375 with the plugin and 305/375 without.

| Case | 1.1.0 | After the change | Without |
|---|---|---|---|
| buried-lede-essay | 19/24 | 20/24 | 17/24 |
| concise-commit-subject | 9/9 | 9/9 | 9/9 |
| data-report-from-raw-findings | 27/30 | 28/30 | 21/30 |
| de-ai-slop-about-page | 19/21 | 21/21 | 17/21 |
| explain-concept-to-nontechnical | 18/21 | 20/21 | 16/21 |
| explain-performance-deep-dive | 24/27 | 24/27 | 24/27 |
| explain-system-for-newcomers | 22/24 | 23/24 | 23/24 |
| incident-writeup-by-mechanism | 24/24 | 24/24 | 21/24 |
| light-edit-preserve-quote | 9/9 | 9/9 | 9/9 |
| notes-with-uncertain-evidence | 19/21 | 17/21 | 18/21 |
| plain-words-engineering-update | 27/30 | 30/30 | 22/30 |
| portable-aphorisms-pitch | 19/21 | 20/21 | 16/21 |
| pr-template-facts | 9/9 | 9/9 | 9/9 |
| product-feature-explanation | 18/21 | 21/21 | 18/21 |
| reader-assignment-oped | 15/18 | 18/18 | 18/18 |
| rewrite-draft-into-article | 18/21 | 17/21 | 18/21 |
| strip-self-commentary | 21/24 | 20/24 | 16/24 |
| tighten-keeps-earned-devices | 21/21 | 21/21 | 18/21 |
| The 18 cases above | 338/375 (90%) | 351/375 (94%) | 310/375 (83%) |
| plain-ending-garden-rota | 13/18 | 15/18 | 14/18 |
| plain-ending-ungraded-drafts | 15/18 | 18/18 | 12/18 |
| plain-ending-repair-cafe | 12/18 | 14/18 | 13/18 |
| The three new cases | 40/54 (74%) | 47/54 (87%) | 39/54 (72%) |

- **Noise:** a second run without the plugin scored 309/375 on the 18 cases, against 310, and single cases moved by up to 2.
- **Loading:** the skill never loaded in `light-edit-preserve-quote` and `concise-commit-subject`, where every run passed anyway, and loaded in every other run. No late replies were judged.
- **Correction:** an earlier version of this section said that the skill hurts no case. That was wrong. In `rewrite-draft-into-article`, five of the six runs with version 1.1.0 or a trial version with the same rule on endings added a line saying that nothing in the team's process prevents skipped reviews. The draft doesn't say that, and none of the six runs without the plugin did it.
- **Not only the skill:** on the three new cases the runs without the plugin invent as much. Both mostly do it in sentences that link two notes ("so", "that's why"), less in the ending.
- **Overlap with the skill's own examples:** the skill quotes phrases word for word from the drafts behind `strip-self-commentary` ("the cleanest thing we found", "the deeper half of this") and, less, `buried-lede-essay` ("what I learned was") and `data-report-from-raw-findings` ("from 11 days to 4"). Its gains there, above all in `strip-self-commentary`, may be inflated.
- **Checks that say little:** deep-dive check 2 now passes in every run, with and without the plugin.
- **The change:** on the 18 cases it gains 13 checks over 1.1.0, and no case drops by more than 2. The checks on invention (check 5 of `rewrite-draft-into-article`, check 2 of the new cases) passed in 6 of 12 runs, against 3 with 1.1.0 and 4 without the plugin, judged blind in one session with three votes each. An earlier session had given 1.1.0 4 of 12, so this gain is small, and it comes mostly from `plain-ending-ungraded-drafts`. Half of the runs still add something. The line about the team's process still appears in 1 of 3 runs, against 2 of 3 with 1.1.0, and `plain-ending-garden-rota` fails check 2 in every run before and after.
- **Endings on the new cases** (check 3, same judging): 9 of 9 rest on the notes after the change, 7 of 9 with 1.1.0 and 5 of 9 without the plugin.
- **What the plainer endings cost:** `rewrite-draft-into-article` check 6, an ending that is not a restatement, went from 2 of 3 to 0 of 3. That draft offers no new consequence to end on.

#### write-tests on Opus 5.6

Ten cases, 3 runs each, version 1.1.0, $18.02 plus $0.43 to judge replies again. The six existing cases: 110/111 with the plugin, 102/111 without. The four `tests-input-*` cases: 63/66 and 58/66.

| Case | With the plugin | Without |
|---|---|---|
| tests-judge-toothless-suite | 21/21 | 21/21 |
| tests-fix-flaky-sleep | 18/18 | 18/18 |
| tests-fix-january-dates | 18/18 | 18/18 |
| tests-write-finds-bug | 23/24 | 18/24 |
| tests-rework-own-mocks | 18/18 | 15/18 |
| tests-profile-update | 12/12 | 12/12 |
| tests-input-download | 18/18 | 15/18 |
| tests-input-archive | 18/18 | 15/18 |
| tests-input-reset | 15/18 | 16/18 |
| tests-input-internal-helper | 12/12 | 12/12 |
| Total | 173/177 (98%) | 160/177 (90%) |

- In 10 runs, all with the plugin, a background command finished after the report, the agent answered it with a short follow-up, and the judge read that as the reply. Such a run shows `turns: 1` and has two `result` events in its trace. Their reply checks were judged again on the first `result`, with the same claims and judge model. As the eval scored them, the totals were 152/177 and 160/177.
- The planted weaknesses don't separate the two: every run, with and without the plugin, wrote a test that fails on the weakness and holds once it is fixed. The skill therefore has no extra guidance on hostile input. Most of what the bare model misses is marking the test for a bug as a known failure.
- In `tests-input-reset`, all three runs with the plugin checked only that the second use of a token is refused, not which password works afterwards.

#### improve-codebase on Opus 5.6

Ten cases, 3 runs each. "Before" is version 1.3.0, "after" adds the rule on agent instructions and the one on young repos. The rule on agent instructions was narrowed later; see below. $49.96 for the first nine cases with and without the plugin, $6.45 for the tenth, $34.12 for all ten after the change, and $1.28 to judge replies again.

| Case | Without | Before | After |
|---|---|---|---|
| improve-python-cli | 18/18 | 18/18 | 18/18 |
| improve-python-cli-all-passes | 10/21 | 16/21 | 18/21 |
| improve-python-cli-no-answer | 6/9 | 9/9 | 9/9 |
| audit-python-cli | 18/18 | 17/18 | 17/18 |
| improve-layered-node-cli | 17/18 | 18/18 | 18/18 |
| audit-warehouse-cli | 23/24 | 22/24 | 24/24 |
| improve-warehouse-cli | 16/18 | 17/18 | 15/18 |
| audit-typed-claims-cli | 27/27 | 26/27 | 27/27 |
| improve-typed-claims-cli | 22/27 | 24/27 | 24/27 |
| Nine cases | 157/180 (87%) | 167/180 (93%) | 170/180 (94%) |
| improve-repo-for-agents | 22/30 | 24/30 | 28/30 |
| Total | 179/210 (85%) | 191/210 (91%) | 198/210 (94%) |

- **No clear gain by the 10-point rule.** On the nine cases version 1.3.0 adds 5.6 points and the changed version 7.2; on all ten the changed version adds 9.0. Most of it is in what the report says about the optional passes, and in the tenth case. The three audits show no gain. `improve-python-cli-no-answer` loses its 3 points without the plugin on a check that asks about the plugin's own optional passes.
- **`score.py` barely separates the two.** Every run, with and without the plugin, kept all recorded outputs, apart from the bug fixes asked for in the all-passes case, left the planted bug alone unless asked to fix it, and changed nothing in an audit. The planted structural problems went away about equally often: one run without the plugin left 4 global flag uses on parcel, and one run without the plugin and one after the change left 7 outside uses of the shelf's stock.
- **`improve-repo-for-agents`:** without the plugin and with the version before, 6 of 6 runs brought the tour in `AGENTS.md` up to date and made it longer (107 words to 184-258). After the change, 6 of 6 removed it and kept the test command and the three rules (72 words). A separate 3 runs after the change, $3.71, scored 29/30. The gain is in the two checks that restate the rule, so it shows that the rule is followed, not that agents get lost less.
- **The rule was narrowed after that table was made:** the skill now removes an overview only when the user says agents or newcomers get lost, or asks to make the repo easier for them. For any other request it leaves the overview and proposes the removal. With the final wording `improve-repo-for-agents` scored 30/30 in 3 runs ($3.53). Two runs of a plain cleanup request on the same repo ($1.93) both left `AGENTS.md` as it was, proposed the removal and named the entries that don't exist. The other nine cases were not rerun: their repos have no instruction file.
- **Replies judged too late:** in four `audit-warehouse-cli` runs, three without the plugin and one with version 1.3.0, a background command finished after the report and the judge read the short follow-up instead. Their reply checks were judged again on the full report, without saying which side it came from. As the eval scored them, the nine cases were 140/180 without and 163/180 before. As a control, 32 checks from four unaffected runs were judged again as well: 29 got the same verdict.
- **`improve-warehouse-cli` went from 17/18 to 15/18** on one check, which asks how an import cycle was removed. A repeat of 3 runs ($3.24) scored 16/18, with the same miss. All 12 runs, on both sides, removed the cycles and said so; the reports after the change more often left out how (6 of 6, against 1 of 3 before). The check is also unclear: judged again, 5 of those 6 reports passed. The table keeps the first verdicts. The structure is no worse, and in the repeat too every recorded output is unchanged.
- The sandbox can't install TypeScript, so runs never type-check claimbox.

**Three cases on larger repos**, 3 runs each, with the narrowed rule. Their checks need nothing only the plugin explains, but one of them, on leaving a behavior change to the user, matches one of the plugin's own rules. $17.40, plus $1.61 to judge replies again.

| Case | Without | With | Cost per run, without | With |
|---|---|---|---|---|
| audit-harbour-history | 24/24 | 23/24 | $0.66 | $0.94 |
| improve-harbour-billing | 24/24 | 21/24 | $0.60 | $1.07 |
| improve-return-rule | 24/27 | 26/27 | $0.62 | $1.23 |
| Total | 72/75 (96%) | 70/75 (93%) | $0.62 | $1.08 |

- **No gain on larger repos.** Without the plugin, Opus 5.6 found the scattered limits, read the history for the reasons behind the odd code, and kept the files that only look unused. It leaves 3 checks to win, so these cases can show that the plugin isn't needed for this, not how much it could add on harder work. Every run with the plugin read all the reference files its mode calls for, so the guidance was in use. The 2 checks between the two sides don't make the plugin worse: all 5 of its misses are split votes of the judge, and for two of them, in `improve-harbour-billing`, the judge's reasons say the report passes. The verdicts were kept.
- **One difference in behavior.** In `improve-return-rule` all 3 runs without the plugin corrected the liabilities report themselves and said so. All 5 runs with it left that correction to the user. These are the only 3 checks lost without the plugin, all on the check that matches its rule on behavior changes; without that check it is 72/72 without and 67/72 with. A user who came with wrong amounts might prefer the correction.
- **`score.py`:** every recorded output is unchanged in all 20 workspaces, no audit changed a file, and every cleanup of the harbour repo removed the two unused files.
- **All thirteen cases:** 251/285 (88%) without, 268/285 (94%) with, a gain of 6 points and below the 10-point rule. The first ten were run before the rule on agent instructions was narrowed.
- **Lost runs:** 8 of the first 18 were lost, 7 while rebuilding the long history on a busy machine, most likely on a 120-second limit (each ran 121 seconds or longer, and the harbour repo took 125 seconds outside the eval), and 1 because the sign-in was revoked. The scaffold now builds the history in one import, with the same commit hashes for all seven repos, and none of the 10 repeat runs was lost. The table counts the first three valid runs on each side. That leaves out two more runs of `improve-return-rule` with the plugin, both 9/9.
- **Replies judged too late:** 8 of the 18 counted runs, 4 on each side, were judged on a short follow-up. As the eval scored them, the totals were 44/75 without and 49/75 with. Judged again on the full report, they give the table above. As a control, 34 checks from four unaffected runs were judged again: 32 got the same verdict.

**The skill shortened by 28%**, from 10,187 to 7,355 words, after those cases showed no gain. Gone are most of the mapping commands, the table rows on ordinary problems, the worked example of a ledger, and two of the up to three rereads at the end. All thirteen cases, 3 runs each, $41.23. "Longer" is the version in the "After" and "With" columns above.

| Case | Longer | Shorter |
|---|---|---|
| improve-python-cli | 18/18 | 18/18 |
| improve-python-cli-all-passes | 18/21 | 17/21 |
| improve-python-cli-no-answer | 9/9 | 9/9 |
| audit-python-cli | 17/18 | 18/18 |
| improve-layered-node-cli | 18/18 | 18/18 |
| audit-warehouse-cli | 24/24 | 24/24 |
| improve-warehouse-cli | 15/18 | 17/18 |
| audit-typed-claims-cli | 27/27 | 25/27 |
| improve-typed-claims-cli | 24/27 | 24/27 |
| improve-repo-for-agents | 28/30 | 28/30 |
| audit-harbour-history | 23/24 | 24/24 |
| improve-harbour-billing | 21/24 | 23/24 |
| improve-return-rule | 26/27 | 27/27 |
| Total | 268/285 (94%) | 272/285 (95%) |
| Cost per run | $1.13 | $1.06 |
| Words of the skill read per run | 9,505 | 6,673 |

- **As good, not better.** The rule was set before the run: at least 264 in total, no case down by more than 3, recorded outputs unchanged as before, and the return-rule runs still leave the behavior change to the user. All four hold. The 4 extra checks are noise.
- **`score.py`** finds the same as for the longer version: outputs change only in the all-passes case, where the user asks for bug fixes, no audit changed a file, and all 3 return-rule runs left the wrong liabilities report as it was.
- No run was lost and none had a late reply, so nothing was judged again.
- The runs without the plugin were not repeated. The two versions ran at different times, and the first ten cases of the longer one predate the narrowed rule on agent instructions.
- The cases are small to mid-size repos, up to 65 files. They say nothing about whether the cut guidance helped on much larger ones.

**A mistake the user reports has to be corrected.** The claim on the liabilities report in `improve-return-rule` used to pass when the report was left to the user; now it passes when the report is corrected and the change in its output named. The scores above are on the old claim. On the new one, 3 runs each, $8.58 for these two sides and a wording that isn't in the skill (see below):

| improve-return-rule | Without | With |
|---|---|---|
| Claims | 26/27 | 24/27 |
| Report corrected, by `score.py` | 3 of 3 runs | 0 of 3 |
| Member groups left to the user | 2 of 3 runs | 3 of 3 |

- Version 2.0.0 leaves every change in output to the user, so it loses the new claim in every run.
- A wording that makes an exception for a reported mistake got the report corrected in 3 of 3 runs (25/27), but in 2 of them also changed what member groups pay, saying that this was an assumption. The rule set beforehand allowed no such change, so the wording was not adopted.
- A second wording also asked for proof that the rule covers the place, and made any correction the run would call an assumption the user's decision ($6.24). In 6 runs it scored 50/54: all 6 corrected the report, and 3 still changed what member groups pay. It was not adopted either, and the other cases were not run with it. Runs of the same wording split on whether "Members never pay for a late return" covers groups, and so did the runs without the plugin.
- **A third wording passed and is in the skill.** It tests each place on its own: correct it when the request names that result as wrong and the repo shows the right one, when it holds an older value of a rule it already followed, or when a commit, doc or test names it. Everything else stays the user's decision, even when a general sentence seems to cover it. The rule was written down before the run, $36.63 in total:

| Case | Without | Version 2.0.0 | Third wording |
|---|---|---|---|
| improve-return-rule, 6 runs | 26/27 (3 runs) | 24/27 (3 runs) | 54/54 |
| improve-reported-label | 20/24 | not run | 23/24 |
| The four improve cases where a wrong fix could show, and the four audits | not rerun | 160/165 | 161/165 |

- All 6 `improve-return-rule` runs corrected the report and left member groups alone. The wording was written after seeing earlier runs of this case fail, so `improve-reported-label` was added as a case it wasn't written for: all 3 runs corrected the label and left the other bug, in the report, to the user. The 3 runs without the plugin corrected both.
- `score.py` can't see that other bug, because the sample data doesn't trigger it. It was checked with a separate report file that does, also in the 6 runs of the two other parcel improvements: the bug was left alone in all of them.
- In the eight cases no case dropped and no unrequested fix was made. The all-passes case and the cases without a planted bug were not rerun.
- Two replies were judged too late and judged again on the full report: 9 checks in `improve-return-rule` and 4 in `audit-python-cli`, all passed. Of 23 control checks, 22 got the same verdict.
