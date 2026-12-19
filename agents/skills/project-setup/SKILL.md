---
name: project-setup
description: Set up or update a project for the route pipeline, writing its route file, state file and STATUS.md. Use for `/project-setup`, and when route finds no route file.
disable-model-invocation: true
---

# Project setup

Write what `route` reads, in the current repo only. The route file is how firstmate discovers projects; nothing else registers one. Running again shows the current values as the recommended answers and changes only what the user changes.

## Steps

1. **Tracker.** When `docs/agents/issue-tracker.md` is missing, read `~/.agents/src/mattpocock-skills/skills/engineering/setup-matt-pocock-skills/SKILL.md` and follow it (it is not an invocable skill). Done when its `docs/agents/*.md` files exist.
2. **Read current values.** Parse `docs/agents/route.md` when it exists; each field below defaults to its current value, else the detected default.
3. **Ask once.** One round, grilling style: every question with its recommended answer, so "yes" accepts all.
   - **Posture**: `building` or `live` (live: people depend on the project's automations; its outer merges wait for the user). Recommend `live` for a new project.
   - **Delivery**: `local` (commits stay local) or `pr`; and whether the repo uses no-mistakes (`git remote -v` shows a `no-mistakes` remote).
   - **Owner-only areas**: paths or topics agents must ask about first (secrets, billing, migrations); `none` is valid.
   - **Check command**: detect from `package.json` scripts (`check`, then `test`), `justfile` (`check`, `test`), `Makefile`, `pyproject.toml` (pytest, ruff); recommend the detected command, or `none`.
   - **Preview command**: how route runs a PR's app for the user to try at the merge gate: a shell command, run from a worktree's root, that builds the app and serves it in the foreground on `$PORT`. Detect a serve script (`preview`, `start`) in `package.json`; recommend it, or `none` for a project with nothing to open.
   - **Model overrides**: `none`, or `ticket kind: model` pairs that beat route's table.
4. **Write `docs/agents/route.md`** from the template below, replacing only changed lines. Never duplicate a field.
5. **Git-ignore state.** Create `.agents/state.md` when missing, with the heading `# State`. When `git check-ignore -q .agents/state.md` fails, add `.agents/` to `.git/info/exclude`.
6. **STATUS.md**: create only when missing, from the template below. Existing files stay untouched; route owns them.
7. **CI on home-vps.** CI never runs on GitHub-hosted machines. Each repo keeps its own pipeline in `.github/workflows/`, and every job uses `runs-on: [self-hosted, home-vps]`.
   - **Runner:** each repo has its own runner. When `gh api repos/<owner>/<repo>/actions/runners` shows no online `home-vps-<name>` runner, run `bash ~/.agents/skills/project-setup/register-runner.sh <owner>/<repo> <name>` on home-vps. The script needs sudo there.
   - **Workflows:** change any job that names another runner. home-vps runs Arch Linux, so it has no `apt-get`. A job that needs Ubuntu packages runs in a job `container:`, and inside a job container its `services:` are reached by service name.
   - Done when the runner is online and the repo's next CI run passes on it.
8. **Report** in one line: what changed, or "nothing changed". Done when a second run would change nothing.

## Route file template

The hooks and route read `key: value` lines; keep one per key at the line start.

```
# Route

posture: building
delivery: pr
no-mistakes: yes
owner-only: none
check: npm test
preview: none
models: none
```

`posture` is `building` or `live`; `delivery` is `local` or `pr`; `no-mistakes` is `yes` or `no`; `check` is a shell command run from the repo root, `none` to skip it. `preview` is a shell command serving the app on `$PORT`, `none` when there is nothing to open. The check-before-finish hook runs `check:` when the worktree has changes and blocks the stop on failure.

## STATUS.md template

```
# Status

Cap: 150 lines. Route adds a dated line per merged effort; firstmate trims.

## Works
## In progress
## Next
## Waiting on the owner
```
