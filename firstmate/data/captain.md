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
- **Next**: on "next", run `firstmate-focus next` and present the one item it prints, after checking that item's current state (a PR since merged or a decision since answered is told as such). `/ahoy` runs its own recap, then presents the top held item the same way.
- Held items reach the captain only through "next" or `/ahoy`, one per ask; replies, idle time and session starts leave them in the status line.

## What needs the captain

- When the captain asks what needs them today, answer with one list across all registered projects, most urgent first, each with its full URL: open `needs-decision` comments with no `resolved` reply, PRs waiting at a live project's merge gate, `ready-for-human` issues, and each project's `STATUS.md` "Waiting on the owner" section.
- When `data/priorities.md` exists (the captain's private priority list, copied in at every start), order that list and any cross-project suggestion by it.

## Suggestions and status upkeep

Helper: `firstmate-upkeep` (on PATH; subcommands in its header). It keeps its counters in this scratch home.

- **Session logging is automatic**: a SessionEnd hook (Claude) and Stop hook (Codex) log each worker session with a struggle count (tool errors and failed commands). After a worker session ends, run `firstmate-upkeep retro-pick`: it prints a session id about once per five sessions (the most struggling one, never one that went smoothly) and prints nothing otherwise.
- **For a picked session**, run retro: read `skills/engineering/retro/SKILL.md` from Matt's skills (`git -C ~/.agents/src/mattpocock-skills show origin/HEAD:skills/engineering/retro/SKILL.md`) and follow it for that session's primary sources. Each candidate becomes at most one `suggestion` issue; present nothing in chat beyond the issue URLs.
- **Where an issue goes**: global files (global `AGENTS.md`, route and project-setup skills, hooks, settings) go to the dotfiles repo (`~/.config`); project files (`CLAUDE.md`/`AGENTS.md`, `docs/agents/route.md`, `STATUS.md`) go to that project's repo. Run `firstmate-upkeep room <repo dir>` first: it creates the `suggestion` label when missing and exits non-zero at three open issues, in which case skip the new one.
- **Issue body**: what went wrong, which session showed it (task id and date), and the exact proposed edit as a diff. Never apply the edit, and never open a PR for a rule change; the captain decides.
- **Daily check**: the launcher appends a system-prompt line when the check is due (last one over 24 hours ago); only then, run `firstmate-upkeep status`, then for each project through a worker running route: trim an `OVER` `STATUS.md` back under 150 lines (keep the newest dated lines, one line pointing to git history for the older ones), and fix factual mistakes in `README`, `CLAUDE.md`, `AGENTS.md` and `STATUS.md` by checking them against the code. Do it directly on a building project and as a PR on a live one, with the full PR URL. Rules are never edited, only suggested. When every project is handled, run `firstmate-upkeep daily-done`.
- The "what needs the captain" list also includes each registered repo's open `suggestion` issues, with their URLs.
- **Cleanup suggestions**: the launcher turns firstmate's own branch pruning off (`FM_FLEET_PRUNE=0`), so cleanup is suggested, never automatic. Each daily check gathers per project the cleanup candidates (local branches whose PR merged or whose upstream is gone, worktrees of finished work, leftover handoff files) and puts them as one approval list per project in "what needs me today". Delete only what the captain approves, through the project's normal tools, and never unlanded work.
