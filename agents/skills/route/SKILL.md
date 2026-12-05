---
name: route
description: Route work to cheap model tiers and parallel subagents. Use before spawning subagents for implement-spec, implement, triage or review, when to-tickets labels tickets, and when a hook blocks with "route:".
---

# Route

Orchestration rules for the Pocock skills. The main session coordinates and never implements a ticket itself.

## Tiers

A ticket's `model:` label picks the model. `to-tickets` sets one on every ticket, `model:sonnet` unless the table says otherwise, and lists the files it will change.

| Label | Claude Code | Codex | Work |
|---|---|---|---|
| `model:haiku` | haiku | `gpt-6-luna` | exploration notes, status relays, claiming tickets, cleanup, merging clean branches, one issue per agent in `triage` |
| `model:sonnet` | sonnet | `gpt-6.1-sol` | normal tickets, `to-spec` drafting |
| `model:opus` | opus | not run: leave for a Claude Code opus session | migrations, store or schema, apply or submit logic, concurrency, merge conflicts, final `code-review` |

Haiku and Luna never write code that gets merged. Create a missing label with `gh label create model:haiku` (and `model:sonnet`, `model:opus`).

## Main session or subagents

- Main session: `grill-me`, `grill-with-docs`, `wayfinder`, `to-spec`, `to-tickets` (a haiku exploration agent may feed it).
- Fan-out: `implement`, `implement-spec`, review, `triage`.

## Fan-out

The main session picks the agent count. Run every ticket whose blockers are done at once, except tickets with overlapping changed files: those run one after another. This overrides the global approval rule for swarms.

## Tokens

- Hand agents context pointers (spec, ticket, notes file), never pasted text.
- One exploration agent writes notes to a file outside the repo; implementers read it.
- Agents report a few lines: commit or PR, pass or fail.

## Failure

A ticket has failed when tests or typecheck stay red after the agent reports done, the agent is stuck, the merger hits a conflict it cannot resolve, or the agent runs out of tool calls. Retry once at the same tier, then move up one tier. When opus fails, add `ready-for-human` to the ticket with a note and carry on with the other tickets.

## Usage guard

`usage-guard` (a `PreToolUse` hook) blocks with a message starting "route:".

- 7-day usage ahead of an even spread over the week: a one-time warning per session (not a block). Prefer cheaper tiers and fewer agents.
- 5-hour usage at 95%: spawn nothing new; in-flight agents finish their ticket. At 98%: edits are blocked too.
- Claude Code overflow at 95-97%: the hook cannot launch workers, so its block message tells the orchestrator to dispatch each new non-Opus ticket to Codex in a herdr tab (`herdr worktree` for the branch, `herdr tab create`, run `codex` on the ticket, Codex model from the tier table) instead of stopping. A spawn whose `model` is opus or whose prompt has `model:opus` waits for the reset. At 98% and for Codex's own window the plain stop applies.
- Every in-flight agent commits its work to its own task branch (local, no push).
- The orchestrator writes one handoff with `session-handoff` (task graph with each ticket done, in flight or not started, branches, worktrees, PR links, next action), then schedules its own resume at the reset time with the continuation prompt: Claude Code uses `CronCreate`; Codex has no scheduler, so the handoff ends with the prompt.
- 7-day usage at 95%: same handoff, no scheduled resume.
