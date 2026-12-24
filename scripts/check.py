"""Structural checks for the repo. Runs in CI; run it locally before pushing.
usage: python3 scripts/check.py"""
import json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
errors = []
def fail(msg): errors.append(msg)

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")

def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None

def field(fm, key):
    m = re.search(rf"^{key}:\s*(.+)$", fm, re.M)
    return m.group(1).strip() if m else None

# marketplace: every skill in exactly one plugin
market = json.loads((root / ".claude-plugin/marketplace.json").read_text())
owner = {}
for plugin in market["plugins"]:
    name = plugin.get("name", "?")
    for key in ("name", "version", "author"):
        if key not in plugin:
            fail(f"marketplace: plugin {name} has no {key}; copy the shape of another plugin entry")
    if not SEMVER.match(plugin.get("version", "")):
        fail(f"marketplace: plugin {name} version {plugin.get('version')!r} is not semver; a new plugin starts at \"1.0.0\"")
    for path in plugin.get("skills", []):
        skill = path.removeprefix("./")
        if not (root / skill / "SKILL.md").is_file():
            fail(f"marketplace: {name} lists {path}, which has no SKILL.md; create it, or fix the path (skills live at ./skills/<name>)")
        if skill in owner:
            fail(f"marketplace: {skill} is listed in both {owner[skill]} and {name}; keep it in one")
        owner[skill] = name
for md in sorted(root.glob("skills/*/SKILL.md")):
    skill = str(md.parent.relative_to(root))
    if skill not in owner:
        fail(f"marketplace: {skill} is not listed in any plugin; add \"./{skill}\" to one plugin's skills array in .claude-plugin/marketplace.json")
for md in sorted(root.glob("skills/*/**/SKILL.md")):
    if md.parent.parent != root / "skills":
        fail(f"{md.relative_to(root)}: skills can't be nested; move the folder to skills/{md.parent.name}")

# each SKILL.md
skill_names = []
for md in sorted(root.glob("skills/*/SKILL.md")):
    folder = md.parent.name
    text = md.read_text()
    fm = frontmatter(text)
    if fm is None:
        fail(f"{folder}: SKILL.md has no frontmatter; start it with name, description and metadata (author, version) between --- lines, as the other skills do"); continue
    skill_names.append(folder)
    if field(fm, "name") != folder:
        fail(f"{folder}: name is {field(fm, 'name')!r}, expected the folder name")
    desc = field(fm, "description") or ""
    if not desc:
        fail(f"{folder}: description is missing; say what the skill does, then \"Use whenever ...\" with the requests that should load it")
    elif len(desc) > 1024:
        fail(f"{folder}: description is {len(desc)} characters, the limit is 1024; shorten it")
    meta = re.search(r"^metadata:\n((?:[ \t]+.+\n?)+)", fm + "\n", re.M)
    block = meta.group(1) if meta else ""
    if not re.search(r"^\s+author:\s*Niels Kootstra\s*$", block, re.M):
        fail(f"{folder}: metadata.author must be Niels Kootstra")
    if not re.search(r'^\s+version:\s*"\d+\.\d+\.\d+"\s*$', block, re.M):
        fail(f'{folder}: metadata.version must be a quoted semver, e.g. "1.0.0"')
    lines = len(text.splitlines())
    if lines >= 500:
        fail(f"{folder}: SKILL.md is {lines} lines, keep it under 500 by moving detail to references/")
    linked = set(re.findall(r"\]\(([^)#:\s]+\.md)\)", re.sub(r"`[^`]*`", "", text)))
    for stray in sorted(p.name for p in md.parent.glob("*.md") if p.name != "SKILL.md"):
        fail(f"{folder}: {stray} belongs in references/; move it there and update its links")
    for ref in sorted(p.name for p in (md.parent / "references").glob("*.md")):
        if f"references/{ref}" not in linked:
            fail(f"{folder}: references/{ref} is not linked from SKILL.md; link it under \"Reference files\", saying when to load it")
    companions = re.search(r"^## Companion skills\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    for sibling in sorted(s.split("/")[-1] for s, plugin in owner.items() if plugin == owner.get(f"skills/{folder}")):
        if sibling != folder and not (companions and f"**{sibling}**" in companions.group(1)):
            fail(f"{folder}: add **{sibling}** to a \"## Companion skills\" section at the end of SKILL.md, saying when to hand off to it")

# README: each skill has a row in its own category's table and in the plugin table under Installation
readme = (root / "README.md").read_text()
sections = re.split(r"^(?=#{2,3} )", readme, flags=re.M)
for plugin in market["plugins"]:
    name = plugin["name"]
    section = next((s for s in sections if f"\nPlugin: `{name}`" in s), None)
    if section is None:
        fail(f"README.md: no section for {name}; under \"## Skills\", add a \"### <Category> skills\" section with the line \"Plugin: `{name}`.\" and a table of its skills")
    installed = re.search(rf"^\| `{re.escape(name)}` \|(.*)$", readme, re.M)
    if not installed:
        fail(f"README.md: add a row for `{name}` to the plugin table under \"### As Claude Code plugins\"")
    for path in plugin.get("skills", []):
        skill = path.split("/")[-1]
        if section and not re.search(rf"^\| \[{re.escape(skill)}\]\(skills/{re.escape(skill)}\) \|", section, re.M):
            fail(f"README.md: add a row starting \"| [{skill}](skills/{skill}) |\" to the table in the section of its own plugin, {name}")
        if installed and skill not in re.findall(r"[\w-]+", installed.group(1)):
            fail(f"README.md: add {skill} to the `{name}` row of the plugin table under \"### As Claude Code plugins\"")

# relative links resolve (inline code and fenced blocks ignored)
docs = list(root.glob("skills/*/*.md")) + list(root.glob("skills/*/references/*.md")) + [root / "README.md", root / "AGENTS.md", root / "evals/README.md"]
for doc in docs:
    text = re.sub(r"```.*?```", "", doc.read_text(), flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"^[a-z]+:|^#", target):
            continue
        path = target.split("#")[0]
        if not (doc.parent / path).exists():
            fail(f"{doc.relative_to(root)}: broken link {target}; fix the path or remove the link")

# eval cases: generated folders are gitignored, so check the sources instead
import importlib.util, subprocess, tempfile
trig = root / "evals/triggering"
spec = importlib.util.spec_from_file_location("trigger_cases", trig / "make_cases.py")
trigger = importlib.util.module_from_spec(spec); spec.loader.exec_module(trigger)
cases = trigger.CASES
ids = [c[0] for c in cases]
for dup in sorted({i for i in ids if ids.count(i) > 1}):
    fail(f"evals: triggering case id {dup} is used twice; renumber one in CASES in evals/triggering/make_cases.py")
for cid, exp, ok, diff, prompt in cases:
    for name in [exp] + list(ok):
        if name != "none" and name not in skill_names:
            fail(f"evals: triggering case {cid} names {name}, which is not a skill; fix it in CASES in evals/triggering/make_cases.py")
for name in skill_names:
    positives = sum(1 for c in cases if c[1] == name)
    if positives < 8:
        fail(f"evals: {name} has {positives} positive triggering cases, it needs 8; add them to CASES in evals/triggering/make_cases.py (evals/README.md says how)")
negatives = sum(1 for c in cases if c[1] == "none")
counts = f"{len(cases)} prompts: {len(cases) - negatives} that should load a skill and {negatives} near-misses"
if counts not in readme:
    fail(f"README.md: the triggering counts under \"## Evals\" are out of date; they should read \"{counts}\"")
if (trig / "cases.md").read_text() != trigger.cases_md():
    fail("evals: evals/triggering/cases.md is out of date; rerun python3 evals/triggering/make_cases.py")
for script in ("make_cases.py", "summarize.py"):
    m = re.search(r"^SKILLS\s*=\s*\[(.*?)\]", (trig / script).read_text(), re.M | re.S)
    listed = set(re.findall(r'"([\w-]+)"', m.group(1))) if m else set()
    for name in skill_names:
        if name not in listed:
            fail(f"evals: {name} is missing from SKILLS in evals/triggering/{script}; add it")

# summarize.py finds a case's skill from its id prefix (read as text: importing it needs a results file)
m = re.search(r"^PREFIX\s*=\s*(\{.*?\})", (trig / "summarize.py").read_text(), re.M | re.S)
pairs = re.findall(r'"([\w-]+)"\s*:\s*"([\w-]+)"', m.group(1)) if m else []
prefix_of = "PREFIX in evals/triggering/summarize.py"
for name in skill_names:
    own = [p for p, s in pairs if s == name]
    if len(own) != 1:
        fail(f"evals: {name} has {len(own)} entries in {prefix_of}, it needs exactly one: \"<prefix>\": \"{name}\", with the prefix its case ids start with")
for p in sorted({p for p, _ in pairs if [q for q, _ in pairs].count(p) > 1}):
    fail(f"evals: prefix {p} is used for more than one skill in {prefix_of}; give each skill its own and rename its case ids to match")
for p, exp in sorted({(c[0].split("-")[0], c[1]) for c in cases} - set(pairs)):
    fail(f"evals: triggering cases {p}-NN expect {exp}, but {prefix_of} doesn't map {p} to it; rename the case ids or fix the entry")

# both generators still run (into a temp folder, so the check writes nothing in the repo)
with tempfile.TemporaryDirectory() as tmp:
    for script in ("evals/triggering/make_cases.py", "evals/quality/make_cases.py"):
        out = pathlib.Path(tmp) / script.split("/")[1]
        r = subprocess.run([sys.executable, str(root / script), "--out", str(out)], capture_output=True, text=True)
        if r.returncode != 0:
            fail(f"evals: {script} fails: {(r.stderr or r.stdout).strip().splitlines()[-1]}")

# release workflow offers every plugin
release = (root / ".github/workflows/release.yml").read_text()
m = re.search(r"plugin:.*?options:\s*\[(.*?)\]", release, re.S)
options = {o.strip() for o in m.group(1).split(",")} if m else set()
for plugin in market["plugins"]:
    if plugin["name"] not in options:
        fail(f"release.yml: plugin {plugin['name']} is not an option of the plugin input; add it to options")

if errors:
    print("\n".join(f"✗ {e}" for e in errors))
    sys.exit(1)
print(f"✓ {len(skill_names)} skills, {len(market['plugins'])} plugin(s), {len(cases)} eval cases")
