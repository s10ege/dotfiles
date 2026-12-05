# Brief

Every subagent and Codex worker gets a brief in this shape. Point at material; paste nothing a pointer can reach.

```markdown
# <ticket or task title>

Shape: change | exploration report. Model: <model>, effort <effort>.

## Intent
<The user's own ask (the ticket's "What to build", or the user's words) plus the context needed to read it. Acceptance is judged against this section, so keep it to what was asked.>

## Spec
<Build instructions only: the spec and ticket links, notes files, the stage file to follow (implement or tdd for a change). Name what stays out of scope.>

## Setup
<Change:> You work in <absolute worktree path> on branch <branch>, based on <integration branch>. First confirm `git -C <path> rev-parse --show-toplevel` prints that path and that it is not the project's main checkout; otherwise stop and report.
<Exploration report:> Write only <notes file path>. For a wayfinder research ticket that path is inside <absolute worktree path> on branch `research/<name>`; confirm the worktree as for a change.

## Done
<Change:> Commits on the branch, `<check command>` green, the integration branch tip merged in. Merging into the integration branch or main is the merger's job.
<Exploration report:> Findings with evidence (commands run, file:line) and a recommendation, in the notes file. A research ticket also commits it and pushes the branch; no PR.

## Report
Under 10 lines, outcome first: branch and commit or notes path, checks passed or failed, each Log decision (choice, reason, rejected alternative), and any Ask decision as `needs-decision [key=<slug>]` text for the coordinator to queue.
```
