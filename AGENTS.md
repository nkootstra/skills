# AGENTS.md

- Never start a paid eval (`claude plugin eval`) without approval.
- Never edit an existing version, of a skill or a plugin; the release workflow does. New ones start at `1.0.0`.
- Write in our own words, everywhere in the repo. Don't copy from, name or credit other people's skills or their authors. Naming a library a skill tells the agent to use is fine.
- Before adding a skill, changing a skill's description or guidance, or touching evals, read [evals/README.md](evals/README.md).
- Before a pull request, run `python3 scripts/check.py`, `python3 evals/quality/score.py verify`, `claude plugin validate .` and `npx skills add . --list`.
- Release notes list commit subjects: write them for that reader, one plugin per commit, without tool or model attribution.
