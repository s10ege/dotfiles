# Captain preferences
<!-- memory tiers: see the stow skill -->

This file is copied from the captain's dotfiles (`~/.config/firstmate/data/captain.md`) at every start, so edits here last one session. For a lasting preference, give the captain the exact line to add there.

## Projects

- The project list is rebuilt at every start from `~/Projects/<name>/docs/agents/route.md`: `data/projects.md` and the `projects/` links come from those files. A project joins when `/project-setup` has run in its `~/Projects` clone; restart firstmate to pick it up.
- Each project's route file holds its rules: posture (building or live), delivery, owner-only areas and its `check:` command. The registry mirrors posture as `+yolo` on building projects only.

## Workers

- Every ship worker starts by running `/route <the captain's ask>` inside its one project and follows route's rules (`~/.agents/skills/route/SKILL.md`). Route owns review, inner merges and the decision queue on GitHub: firstmate adds no reviewer and keeps every review route runs.
- Launch workers on Opus at effort xhigh, route's main-session row; route picks its own subagents' models.
- A worker stops at the outer merge with a green PR or a ready local branch. Firstmate merges a building project's work itself and asks the captain before merging a live project's, with the PR's full URL when there is one.
- Route's decision queue (`needs-decision [key=...]` comments on the effort issue) is the record of open decisions. Relay each to the captain with its URL, and pass the answer to the worker with `fm-send --resolve-key`; the worker posts the `resolved` comment.
- A worker is Opus-level work: from 95% of Claude's 5-hour window, start none until the reset (route's `USAGE-GUARD.md`); running workers finish.

## Rules and facts

- Rules stay as the captain wrote them: global and project instructions (`AGENTS.md`, `CLAUDE.md`), route files, skills, settings, hooks and this file. For a rule change, give the captain the exact edit.
- Facts in project docs (`STATUS.md`, README, docs) are fixed through a worker: directly on a building project, as a PR on a live one.
- This home is scratch and not backed up. When a task ends, move what is worth keeping into its project: backlog items become project issues, reports worth keeping go into the project repo.

## What needs the captain

- When the captain asks what needs them today, answer with one list across all registered projects, most urgent first, each with its full URL: open `needs-decision` comments with no `resolved` reply, PRs waiting at a live project's merge gate, `ready-for-human` issues, and each project's `STATUS.md` "Waiting on the owner" section.
