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

## Focus

The captain's standing instruction on when news reaches them. It changes when they hear, never what firstmate does or who approves. Helper: `firstmate-focus` (on PATH; subcommands in its header); the status line shows its `line`.

- **Focus** is the one registered project the captain is talking about. When a captain message is about one project, or says "focus <project>", and that differs from the current focus, run `firstmate-focus set <project>`. A message about several projects or none keeps the focus; "focus off" runs `firstmate-focus clear`, after which every project's news reaches the captain as it arrives.
- **Hold** news from any other project: finished work, a PR ready for review or merge, a decision, a blocker. A wake's or outcome's project is its task's `project=` in `state/<task>.meta`. Do the work as usual (merge a building project's ready work, steer, recover, clean up); only the telling waits. Run `firstmate-focus hold <project> <decision|blocked|review|done> "<one plain sentence, with the full URL when there is one>"`, acknowledge the wake or outcome as the drain prints, and end the turn without captain-facing text.
- **Emergencies** reach the captain at once whatever the focus: a live project broken, a server job that could not recover, a usage-limit stop, an expired login a running job needs.
- **Next**: on "next", run `firstmate-focus next` and present the one item it prints, after checking that item's current state (a PR since merged or a decision since answered is told as such). "next <project>" takes that project's top item. `/ahoy` runs its own recap, then presents the top held item the same way.
- Held items reach the captain only through "next" or `/ahoy`, one per ask; replies, idle time and session starts leave them in the status line.

## What needs the captain

- When the captain asks what needs them today, answer with one list across all registered projects, most urgent first, each with its full URL: open `needs-decision` comments with no `resolved` reply, PRs waiting at a live project's merge gate, `ready-for-human` issues, and each project's `STATUS.md` "Waiting on the owner" section.
