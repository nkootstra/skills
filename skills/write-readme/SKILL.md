---
name: write-readme
description: Write or update a project's README from what the repository actually contains, so a newcomer can get from clone to a working setup without asking anyone. Use whenever the user asks to write, generate, update, fix or restructure a README; to document a repo, its setup, its scripts or how to run it locally; says the README or setup docs are outdated or that a new contributor couldn't get the project running; or renamed scripts, env vars or packages and the docs need to follow. Works for apps and services, libraries, CLIs, monorepos, plugin or skills repos and infrastructure code, in any language.
argument-hint: "[path to the project, if not the current repo]"
metadata:
  author: Niels Kootstra
  version: "2.0.0"
---

# Write README

A README takes a reader who has never seen the project from clone to a running or used project, without asking anyone. Length follows from the project.

## Rules

- **Document only what the repo shows.** Every command, env var, port, service, deploy step and version comes from a file you read. Leave out a section the repo has no facts for: with no deploy config, that means no Deployment section unless the user asks for one.
- **Mark what you can't find.** When the reader needs a fact to install, run or use the project and the repo doesn't have it, such as whether the package is really published, write a visible `TODO:` instead of guessing or staying silent. Do the same in a section the user asked for.
- **Follow the setup as a newcomer would.** Run the safe commands, in order, in a scratch copy, and trace the rest to the script or target that defines them. Never run one that deploys, deletes data or needs credentials.
- **When sources disagree, document the path that works.** Docs, scripts, CI and code drift apart: check which one the code supports, and name the mismatch in your report.
- **Update an existing README, don't regenerate it.** Fix what is stale and add what a newcomer is missing. Keep the rest: its voice, badges, section order, and content you can't verify but have no reason to doubt.
- **Link to long reference material** such as schemas, full option lists or package READMEs instead of copying it.

Write to `README.md` at the project root unless the user named another path.

## Report

End with a few lines: what you wrote, or which stale items you fixed; which commands you ran and whether they passed; every mismatch you found in the repo; and every `TODO:`, with what would resolve it.

## Companion skills

- **write-prose**: hand off when a section is long explanatory prose (a design rationale, a migration story, an architecture essay) whose argument matters more than its commands.
