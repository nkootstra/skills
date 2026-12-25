# Mapping a codebase

Git history decides which files deserve a close read. Collect the two lists below before reading any file closely, and get the areas and the imports between them from the code. Both scripts run from the repo root and only read. Save them outside the repo. Skip lockfiles, vendored and generated files in what they print.

## Contents

- [What changes](#what-changes)
- [What changes together](#what-changes-together)
- [Reading the map](#reading-the-map)

## What changes

The hotspot score is commits in the last 12 months times current lines. Commits alone favor small files that are edited often for good reasons, such as a route table or a changelog.

```python
"""Files ranked by commits in the window times current line count.
usage: python3 hotspots.py [since] [top]   e.g. python3 hotspots.py "12 months ago" 30"""
import collections, subprocess, sys

since = sys.argv[1] if len(sys.argv) > 1 else "12 months ago"
top = int(sys.argv[2]) if len(sys.argv) > 2 else 30
git = lambda *a: subprocess.run(("git",) + a, capture_output=True, text=True, check=True).stdout
tracked = set(git("ls-files").splitlines())
commits = collections.Counter(
    f for f in git("log", f"--since={since}", "--no-merges", "--name-only", "--format=").splitlines() if f in tracked)
rows = []
for path, n in commits.items():
    try:
        with open(path, encoding="utf-8") as fh:
            lines = sum(1 for _ in fh)
    except (OSError, UnicodeDecodeError):
        continue
    rows.append((n * lines, n, lines, path))
print(f"{'score':>8} {'commits':>7} {'lines':>6}  file")
for score, n, lines, path in sorted(rows, reverse=True)[:top]:
    print(f"{score:>8} {n:>7} {lines:>6}  {path}")
```

First run `git rev-parse --is-shallow-repository`: a shallow clone shows almost no history, so fetch the rest with `git fetch --unshallow` when you may, or treat it as thin. Judge the history by its commits, not by the repo's age: a repo of a few weeks with hundreds of commits has enough. With fewer than about 50 commits in the window, it is too thin to rank by. Say so in the report and rank by how many places a change has to touch instead.

## What changes together

Pairs of files that land in the same commit. `share` is how often the less-changed file of the pair changes along with the other one.

```python
"""Pairs of files committed together, as a share of the commits of the less-changed file.
usage: python3 cochange.py [since] [min_together] [top]"""
import collections, itertools, subprocess, sys

since = sys.argv[1] if len(sys.argv) > 1 else "12 months ago"
min_together = int(sys.argv[2]) if len(sys.argv) > 2 else 4
top = int(sys.argv[3]) if len(sys.argv) > 3 else 30
git = lambda *a: subprocess.run(("git",) + a, capture_output=True, text=True, check=True).stdout
tracked = set(git("ls-files").splitlines())
log = git("log", f"--since={since}", "--no-merges", "--name-only", "--format=%x01")
total = collections.Counter(); together = collections.Counter()
for commit in log.split("\x01"):
    files = sorted({f for f in commit.splitlines() if f in tracked})
    total.update(files)
    if 2 <= len(files) <= 25:      # a sweeping commit would link everything to everything
        together.update(itertools.combinations(files, 2))
rows = [(n / min(total[a], total[b]), n, a, b) for (a, b), n in together.items() if n >= min_together]
print(f"{'share':>5} {'both':>4}  pair")
for share, n, a, b in sorted(rows, reverse=True)[:top]:
    print(f"{share:>5.0%} {n:>4}  {a}  <->  {b}")
```

Read each pair against the dependency edges:

| Pair | Meaning |
|---|---|
| Co-changes at 60% or more, and one imports the other | Expected: a module and its test, a type and its only user. Not a finding. |
| Co-changes at 60% or more, and no import links them | The code hides a connection. This is the strongest evidence for question 1 in the problem catalog. |
| One imports the other, and they almost never co-change | A healthy boundary. Leave it alone. |

## Reading the map

Before filling the ledger, write five lines from the map:

1. The areas, and for each one what it is for in a sentence.
2. The direction dependencies should run, and the edges that run against it.
3. The ten files with the highest hotspot score.
4. The co-changing pairs with no import between them.
5. The areas no check covers.

These five lines are also the first section of the report.
