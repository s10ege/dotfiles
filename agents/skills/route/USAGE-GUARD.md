# Usage guard

`usage-guard`, a `PreToolUse` hook, warns or blocks with a message starting "route:".

- **Weekly pace** (a warning, once per session): 7-day usage is ahead of an even spread over the week. Prefer cheaper tiers and fewer agents.
- **5-hour window at 95%**: spawn nothing new; in-flight agents finish their tickets. In Claude Code, up to 97%, dispatch each new non-Opus ticket to Codex in a herdr tab instead: `herdr worktree` for its branch, `herdr tab create`, then `codex` on the ticket's brief with the model and effort from route's table. The Codex worker stops at a ready branch for an Opus or Fable merger. Opus-level work (Opus and Fable tickets, merges, final review) waits for the reset.
- **5-hour window at 98%, or 7-day usage at 95%**: edits are blocked too.

From the first block:

1. In-flight agents finish their tickets; at 98% they commit their work as it stands to their own task branch (local, no push).
2. The coordinator rewrites the effort's state section right away, while edits still work, and keeps it current: each ticket done, in flight or not started, branches, worktrees, PR links, next action, and the continuation prompt `Run /route in <repo> to resume <effort>.`
3. When nothing more can run, it schedules that prompt for the reset time: Claude Code uses `CronCreate`; Codex has no scheduler, so the prompt in the state section is the resume. After a 7-day stop, nothing is scheduled.

For project work the state section replaces the session-handoff file the hook's message names.
