---
name: route
description: Pipeline for project work, from goal to merge, driving Matt Pocock's stage skills with model choice, a decision queue and merge rights. Use for `/route <goal>`, before running a Pocock stage or spawning subagents in a project, and when a hook warns or blocks with "route:".
---

# Route

Route outranks every other skill. Matt Pocock's stage skills decide how each stage is done; route decides who does it, on which model, when work stops for the user, and who merges.

## Terms

- **Effort**: one goal moving through the pipeline. Its **effort issue** is the spec or map issue it hangs off; tiny and small work use its ticket or PR.
- **Gate**: a stop for the user. The **spec gate**: approving the spec and its ticket breakdown authorizes the whole fan-out. The **merge gate**: an outer merge on a live project.
- **Inner merge**: a ticket branch into the integration branch. **Outer merge**: into main.
- **Change** or **exploration report**: the two task shapes. A change ends in commits on a branch; an exploration report ends in a notes file, never a PR.
- **Scout**: a Fable agent writing an exploration report on better approaches. The word is reserved for Fable.
- **Decision queue**: Ask decisions parked as keyed `needs-decision` comments on the effort issue while unblocked tickets continue.
- **Decision log**: one comment on the effort issue listing every Log decision; the user reads it after merge.
- **Building** or **live**: the project's posture in its route file. A live project runs automations people depend on.
- **Risky**: migrations, schema or stored data, concurrency, security, or anything hard to reverse.
- **Route file**: `docs/agents/route.md` (posture, delivery, owner-only areas, `check:` and `preview:` commands, model overrides). **State file**: the git-ignored `.agents/state.md`, one section per active effort.

## Start: `/route <goal>`

1. Orient: read the route file, `STATUS.md` and the state file when present. A bare `/route`, or a goal matching an open effort, resumes that effort from its section; check its open `needs-decision` comments for answers. Without a route file, treat the project as live and suggest `/project-setup`.
2. Size the work and pick stages (Defaults); tell the user the pick in one line.
3. Start the scout in the background when its rule calls for one.
4. Walk the stages: read each stage's file from the stage map and follow it, with the conflict table applied. Rewrite the effort's state section at every stage change.
5. The effort ends when the outer merge lands or waits at the merge gate: report outcome-first with the decision log's link. Once merged, add one short dated line to `STATUS.md` (what changed, link), keeping the file within its 150-line cap, and delete the effort's state section.

## Rules

### Coordination

- The main session talks to the user, runs planning stages, briefs subagents and relays outcomes. All hands-on work, debugging included, goes to subagents with a fresh context.
- Brief every subagent and Codex worker with [BRIEF.md](BRIEF.md).
- When a stage file says to call the Skill tool for a stage in the map, read the mapped file instead.
- A swarm with no approved spec behind it needs the user's approval.

### Decisions

Every choice falls in one group:

- **Ask**: user-visible behaviour or scope the spec leaves open, anything risky, anything in an owner-only area. Research it first; bring a recommendation and the rejected alternatives, worded so "yes" accepts the recommendation. Before the spec gate, ask it live in grilling rounds. After it, post to the decision queue and keep running every ticket it does not block:
  ```
  needs-decision [key=<slug>]: <question>
  Recommendation: <answer>, because <evidence>
  Rejected: <alternative>: <why>
  Blocks: <ticket links>
  ```
  When the user answers, in chat or on GitHub, post `resolved [key=<slug>]: <answer>`, the only thing that closes it; its tickets rejoin the frontier.
- **Log**: every other real choice. Make it, then add a line to the decision log: choice, reason, rejected alternative.
- **Never asked**: style that follows the existing code or the formatter. Anything user-visible belongs to Ask or Log.

### Models

Every ticket carries a `model:` label: `model:sonnet` by default, `model:opus` when risky, `model:fable` only through escalation (`gh label create` a missing one). The route file's model overrides win over this table.

| Role | Model | Effort |
|---|---|---|
| Main session | Opus | xhigh |
| Merger, final code-review, `model:opus` tickets | Opus | xhigh |
| Implementer, `model:sonnet` tickets | Sonnet | high |
| Scout, risky-change review, `model:fable` tickets | Fable | high |
| Exploration notes, nothing else | Haiku | unchanged |
| Second opinion where the repo has no `no-mistakes` remote; overflow (USAGE-GUARD.md) | Codex `gpt-6.1-sol`; `gpt-6-luna` for exploration notes | high |

Claude Code subagents take `model` and `effort`; Codex takes `-m <model> -c model_reasoning_effort=<effort>`.

- **Escalation**: a ticket has failed when its checks stay red after the agent reports done, the agent is stuck or out of tool calls, or the merger hits a conflict it cannot resolve. Move it up one model and relabel it: Sonnet, Opus, Fable. When Fable fails, add `ready-for-human` with a note and carry on with the other tickets.
- **Scout**: once per effort beyond tiny work, plus whenever the user asks. Its report goes to the effort's notes directory. Read it before the spec gate; surface it only when it changes a recommendation.

### Review and merging

- Before every outer merge: Matt's code-review (Opus), a second opinion, and a Fable review when risky. Where the repo has a `no-mistakes` remote, push through no-mistakes with its review on; that review is the second opinion. Elsewhere the second opinion is Codex (`codex review --base <base> -c model="<Codex model>" -c model_reasoning_effort="high"`), run in parallel with code-review. When there is a PR, post the Codex and Fable reviews on it as comments next to code-review's reports (implement-spec step 8), so every review is visible at the merge gate; the no-mistakes review is already on its PR. One fresh implementer fixes the accepted findings; a finding the coordinator rejects becomes a Log decision.
- Only Opus or Fable agents merge, inner and outer. A Sonnet, Haiku or Codex agent that reaches a merge asks the user.
- The outer merge waits for the `check:` command, CI and the reviews to pass. Then a building project merges it and reports; a live project stops at the merge gate with the PR's full URL. Delivery follows the route file.
- **Preview**: when the route file has a `preview:` command, the merge gate comes with the PR running for the user to try. In a worktree of the PR head, run the command in the background with `PORT` set to a free port (3001 first), load the page to confirm it serves, and give its `http://localhost:<port>` URL beside the PR's. Rebuild it when the PR head changes. One preview per project: a newer PR at the gate replaces it, and once the PR merges or closes, stop it and remove its worktree.

### State and reports

- Keep each active effort's section in the state file current:
  ```
  ## <effort>
  Goal: / Stage: / Issues: / Branches and worktrees: / Open decisions: / Next action:
  Updated: <YYYY-MM-DD HH:MM> by <agent and model>
  ```
  Create the file when missing; if `git check-ignore -q .agents/state.md` fails, add it to `.git/info/exclude`. It replaces session-handoff for project work.
- Reports to the user are outcome-first: what finished and what the user must decide, with detail only when it changes what they would do. Every PR gets its full `https://` URL from `gh`. A turn's last message stands alone and lists open decisions with their URLs. Speak in outcomes (the fix, the review, the decision), with internals such as worktrees and briefs left out.
- A firstmate worker runs route inside its one project and reports as its firstmate instructions say.
- When a hook warns or blocks with "route:", follow [USAGE-GUARD.md](USAGE-GUARD.md).

## Defaults

Deviate with a one-line reason in the decision log.

- Size picks the stages:
  - **Tiny** (one obvious change, nothing to decide): implement, review, merge.
  - **Small** (one ticket with open decisions): grilling, then implement. The user confirming shared understanding at the end of grilling is the spec gate.
  - **Large** (several tickets): grilling, to-spec, to-tickets, spec gate, implement-spec.
  - **Huge or foggy** (more than one session holds): wayfinder until its destination is clear, then as large.
  - **Incoming issues or PRs**: triage.
- Run every frontier ticket at once; tickets that change the same files run one after another.
- Hand agents context pointers (spec, ticket, notes) in place of pasted text. Notes and reports go to `~/.cache/route/<repo>/<effort>/`, outside every worktree, linked from the state section. Wayfinder research findings go on a pushed `research/<name>` branch with no PR, linked from the ticket, so they outlive the session and every machine can read them.
- Retry a failed ticket once on the same model, with the failure in the brief, before escalating.
- Check the decision queue for answers whenever a ticket finishes.

## Stage map

Files live under `~/.agents/src/mattpocock-skills/skills/`, a path every agent tool can read.

| Stage | File | Used for | Runs in |
|---|---|---|---|
| wayfinder | `engineering/wayfinder/SKILL.md` | huge or foggy work | main session; research tickets as Sonnet exploration reports |
| grilling (grill-me) | `productivity/grilling/SKILL.md` | small and large work | main session |
| grill-with-docs | `engineering/grill-with-docs/SKILL.md`: grilling plus `engineering/domain-modeling/SKILL.md` | grilling when the project keeps `GLOSSARY.md` or `docs/adr/` | main session |
| to-spec | `engineering/to-spec/SKILL.md` | large work | main session |
| to-tickets | `engineering/to-tickets/SKILL.md` | after to-spec | main session |
| implement-spec | `engineering/implement-spec/SKILL.md` | after the spec gate | main session coordinates |
| implement | `engineering/implement/SKILL.md` | tiny and small work | one Sonnet subagent |
| tdd | `engineering/tdd/SKILL.md` | every implementer | implementer |
| code-review | `engineering/code-review/SKILL.md` | before every outer merge | Opus subagent |
| triage | `engineering/triage/SKILL.md` | incoming issues and PRs | main session; reproductions in Sonnet subagents |
| retro | `engineering/retro/SKILL.md` | only when the user asks; firstmate runs it on struggling sessions | main session |
| writing-for-agents | `productivity/writing-for-agents/SKILL.md` | before writing a skill, AGENTS.md or CLAUDE.md | whoever writes |

## Conflicts

| Stage file says | Route does |
|---|---|
| grilling: put each decision to the user and wait | Live only before the spec gate; afterwards Ask decisions go to the decision queue. |
| to-spec step 2, tdd: confirm test seams with the user | Seams are settled in the spec at the spec gate; a seam it missed is a Log decision. |
| to-tickets step 4: quiz the user until they approve the breakdown | The breakdown is shown at the spec gate; one approval covers spec, breakdown and fan-out. |
| to-spec, to-tickets: apply `ready-for-agent` | Also a `model:` label on every ticket. |
| wayfinder: `wayfinder:` labels are the only labels its tickets carry | `model:` labels go on to-tickets tickets only. |
| wayfinder step 2: no fog, ask the user how to proceed | Continue as small or large work. |
| wayfinder step 5: research findings on a pushed `research/<name>` branch, no PR | Each research ticket is a Sonnet exploration report committed on that branch, not in the notes directory. |
| implement: run code-review after committing | The implementer stops after committing; the Opus review before the outer merge is the review. |
| implement-spec step 5: a merger subagent | The merger is Opus, or Fable after escalation. |
| implement-spec step 7: code-review, then one implementer fixes | Add the second opinion (no-mistakes review, or Codex where the repo has no `no-mistakes` remote) and, when risky, a Fable review. |
| implement-spec step 8: mark the PR ready for review | Building: Opus merges once green. Live: merge gate. |
| code-review: ask for the fixed point and the spec | The brief supplies both. |
| triage: `ready-for-human` | Only after Fable's attempt fails. |
| any stage: tracker missing, run `/setup-matt-pocock-skills` | Suggest `/project-setup`, which runs it. |
