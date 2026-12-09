# Cheatsheet

## Agents: what to use when

One line per command, skill and hook, grouped by when you reach for it. firstmate commands and words work in the `firstmate` chat. In Codex, skills start with `$` instead of `/`. Setup and file locations: [README, Agent setup](README.md#agent-setup).

### Starting work
| Use | What it does | Reach for it when |
|---|---|---|
| `cc` · `co` | Starts Claude Code (Opus, effort xhigh) or Codex (`gpt-6.1-sol`, high) without permission prompts | you open any session |
| `firstmate` | Starts one chat that knows every project with a route file; ask it in plain words and it runs the work as workers in hidden herdr tabs | you want to start and follow work across projects from one place |
| `/bearings` | firstmate: a short digest of where every project stands; `/bearings file` also saves it as a dated report | the morning, or "where did I leave off?" |
| `/route <goal>` | Runs project work from goal to merge: sizes it, picks stages and models, and stops only at the two gates and for real decisions | any change in a project, e.g. `/route add CSV export` |
| `/route` | Resumes the open effort from the project's state file (`.agents/state.md`) | you come back after a break or a usage stop |
| `/project-setup` | Writes the project's route file, state file and `STATUS.md`, plus Matt's tracker files; a rerun changes only what you change | a new project, or moving one from building to live |
| `herdr` | Workspaces with each agent's live state in the sidebar (prefix `ctrl+space`); `herdr worktree ...` gives an agent its own worktree | Claude and Codex work on the same repo (or use `codex --worktree`) |
| `/vps-run` | Runs an agreed written plan unattended on the VPS, with Claude and Codex in durable tmux sessions | a long plan should keep going while the laptop is off |
| "brainstorm this" | Superpowers: talks an open idea through before there is a plan | the goal itself is still fuzzy |

Planning stages route runs for you (Matt Pocock's skills); call one yourself only outside the pipeline:

| Stage | What it does | Reach for it when |
|---|---|---|
| wayfinder | Maps huge or foggy work as decision tickets on the tracker and settles them one at a time | the work is bigger than one session |
| grilling (`/grill-me`) | Interviews you about every open question in a plan, each with a recommended answer | small or large work, before anything is built |
| grill-with-docs | The same interview, also writing the glossary and ADRs as terms and decisions settle | the project keeps `GLOSSARY.md` or `docs/adr/` |
| domain-modeling | Sharpens the project's vocabulary and records decisions in the glossary and ADRs | naming things, or recording an architecture decision |
| to-spec | Turns the conversation into a spec issue, without another interview | grilling on large work is done |
| to-tickets | Splits the spec into thin end-to-end tickets with blocking links; route adds a `model:` label to each | right after to-spec |
| triage | Moves incoming issues and outside PRs through triage, reproduces bugs and writes agent-ready briefs | new issues or a contributor's PR pile up |

### While agents work
| Use | What it does | Reach for it when |
|---|---|---|
| implement-spec | Runs every unblocked ticket at once, each in its own worktree, and merges each into the integration branch | route starts it after you approve the spec |
| implement | One Sonnet agent builds a single change from its ticket | tiny and small work |
| tdd | Test first, red-green-refactor; every implementer follows it | any feature or fix an agent builds |
| `focus <project>` · `focus off` | firstmate: holds other projects' news in the status line while you talk about one (it also follows the project you talk about); emergencies still come through, and `focus off` lets everything through | you are deep in one project |
| `next` | firstmate: tells you the top held item, decisions first, then blockers, reviews and finished work | you are ready to switch context |
| `/quiet` · `/quiet off` | firstmate: keeps routine wake-ups out of the chat while you stay; your requests still run at once | you are chatting and want fewer interruptions |
| `/afk` | firstmate: supervises on its own while you are away and briefs you when you return | lunch, or overnight |
| `/calm` | firstmate: hides routine operational rows in the chat; on Claude Code it works only behind an early-access flag, off in this setup | the transcript is too busy |
| `/lavish-url <url>` | firstmate: snapshots a web page you can mark up (`--mobile` for a phone view); each note becomes a backlog item for the project that owns the site | a site has layout or text bugs to point at |
| Status line | Claude's status line shows 5-hour and 7-day usage, and in firstmate the focus and held items | a glance at the budget or what waits |
| `ccusage daily` · `ccusage blocks` | Claude, Codex and Pi usage and cost by day or by 5-hour block | checking how fast the week goes |
| Usage guard | Warns once per session when the week runs ahead of pace; at 95% of the 5-hour window no new agents start, and at 98%, or 95% of the week, edits stop too; after a 5-hour stop route schedules the resume (`agents/skills/route/USAGE-GUARD.md`) | a "route:" message appears |
| Codex overflow | From 95% of Claude's 5-hour window, new non-Opus tickets go to Codex workers in herdr tabs, which stop at a ready branch; Opus-level work (Opus and Fable) waits for the reset | the Claude window runs low mid-effort |
| `notify-waiting` | Desktop alert when an agent waits for you, only while you are away | you step away from the laptop |

Guards that run on their own:

| Hook | What it does | You notice it when |
|---|---|---|
| git guard | Blocks git commands that can wipe another agent's work (`add -A`, `stash`, `reset --hard`, `commit -a`, `push --force` and similar) | an agent reports a blocked git command; it should stage exact hunks instead |
| `emdash-guard` | Blocks edits, commits and PR or issue text that add an em dash | an agent rewrites a dash |
| `secret-guard` | Scans staged changes with gitleaks before every commit | a commit is blocked for a possible secret |
| `format-after-edit` | Formats edited files with the project's own Biome | the project has a Biome config |
| `check-before-finish` | Runs the route file's `check:` command before the agent finishes and sends it back on failure | an agent keeps going after saying it was done |
| `firstmate-session-end` | Logs each firstmate worker session's struggle count for the retro pick | never; it feeds retro |

### Deciding
| Use | What it does | Reach for it when |
|---|---|---|
| Spec gate | Approving the spec and its tickets once authorizes the whole fan-out | route shows you a spec and ticket breakdown |
| `needs-decision [key=...]` | A question parked on the effort issue with a recommendation and the rejected alternatives while other tickets keep running; answer in chat or on GitHub and route posts `resolved` | a ticket is blocked on your call |
| Decision log | One comment on the effort issue listing every choice made without asking, with its reason and rejected alternative | after a merge, to see what was decided |
| "what needs me today" | firstmate: one list across projects of open decisions, PRs at a live merge gate, `ready-for-human` issues, owner lines from `STATUS.md`, suggestion issues and cleanup lists | the start of the day |
| `/ahoy` | firstmate: recaps what happened since your last message, walks you through open decisions one at a time, then gives the top held item | you come back to the chat |
| `ready-for-human` | Label on a ticket that Sonnet, Opus and Fable all failed | it shows up in "what needs me today" |
| Scout | A Fable agent looks for better approaches in the background, once per effort beyond tiny work; ask for one any time | you suspect there is a better way |
| "show it in lavish" | Opens a plan or diff as HTML you can annotate | a plan or diff is easier to judge visually |
| `model:` label | Sets which model builds a ticket (table below); the route file's `models:` line overrides it per project | a ticket needs a stronger model |

| Model | Effort | Role |
|---|---|---|
| Opus | xhigh | Main session, planning, merges, final code review, `model:opus` (risky) tickets |
| Sonnet | high | Implements tickets (`model:sonnet`, the default) |
| Fable | high | Scout, review of risky changes, tickets escalated past Opus (`model:fable`) |
| Haiku | default | Exploration notes only |
| Codex `gpt-6.1-sol` | high | Second opinion where the repo has no no-mistakes remote, and overflow tickets; `gpt-6-luna` for exploration notes |

A failed ticket moves up one model: Sonnet, Opus, Fable, then `ready-for-human`.

### Merging
| Use | What it does | Reach for it when |
|---|---|---|
| code-review | Opus reviews the changes since a fixed point against the repo's standards and the spec | before every merge into main |
| Second opinion | no-mistakes' review where the repo has a `no-mistakes` remote, otherwise Codex (`codex review --base <base>`) | route runs it next to code-review |
| Fable review | An extra review of risky changes (migrations, stored data, concurrency, security) | the change is hard to reverse |
| Merge gate | On a building project Opus merges once everything is green and reports; on a live one the PR waits for you with its URL | a live project's PR is ready |
| Merge rights | Only Opus or Fable agents merge; Sonnet, Haiku and Codex agents ask you | a non-Opus agent asks to merge |
| git skill | Commits, pushes and opens PRs with only the agent's own hunks staged and a secret scan | any agent commit; `~/.config` uses dotfiles-sync |
| `git push no-mistakes <branch>` · `no-mistakes status` · `/no-mistakes` | AI review, tests, lint and CI before code reaches GitHub | pushing a branch in a gated repo |

### Maintenance
| Use | What it does | Reach for it when |
|---|---|---|
| Update hook | `update-agent-skills` fast-forwards Matt's skills and firstmate after each Omarchy update (no Omarchy: in `/dotfiles-sync apply` and the VM's daily `vps-update`) and notifies when a stage route uses changed, listed in `~/.local/state/agent-skills/stage-changes.txt` | the notification names a changed stage: check route's stage map and conflict table |
| VM update | Daily 04:00 `vps-update.timer` on the VM upgrades pacman, mise and the skill clones with herdr held back; the laptop's Omarchy update runs it with herdr through the `update-peer` hook; a new laptop terminal prints one line when the last run failed, needs a reboot or left herdr stale | that line appears: `ssh home-vps journalctl -u 'vps-update*'`; reboot or restart the herdr server when idle |
| `/updatefirstmate` | firstmate: pulls the latest firstmate and restarts the running session on it | a firstmate update landed while the chat is open |
| `/stow` | firstmate: saves what the session learned and fixes stale work records; lasting preferences go in `firstmate/data/captain.md` here, since its home is scratch | before restarting a long firstmate session |
| Daily check | firstmate, when it starts over a day after the last check: trims `STATUS.md` files over 150 lines, fixes facts in project docs, and lists branches and worktrees to clean up | automatic; approve the cleanup lists |
| `suggestion` issues | firstmate proposes an exact edit to a rule file, at most three open per repo, and never applies it | reviewing what slows agents down |
| retro | Looks back on a session for what slowed the agent down; firstmate runs it on about one in five struggling worker sessions | after a rough session |
| writing-for-agents | How to write skills, `AGENTS.md` and `CLAUDE.md` | before editing any of them |
| `/dotfiles-sync` · `$dotfiles-sync` | Reviews changes here by topic, commits and pushes, then applies them on the peer; add `apply` to pull locally | you changed anything in `~/.config` |
| `/handoff` | Summarizes the session so a fresh one can continue | non-project sessions; project work keeps its state in `.agents/state.md` |
| `~/.config/agents/AGENTS.md` | Global rules for Claude, Codex, opencode and Pi | a rule should change for every agent |
| `skillspector scan <dir> --no-llm` | Checks a skill for security issues | before installing a new skill |
| Tests | Each hook and helper has a test (`agents/bin/test-*`, `agents/bin/usage-guard.test.sh`, `claude/test_git_guard.py`, and `agents/skills/project-setup/test.py` for `format-after-edit` and `check-before-finish`) | after changing a hook or helper |

## Terminal tools
| Tool | What | Use |
|---|---|---|
| atuin | Searchable shell history | `Ctrl+R` |
| yazi | File manager (cds you where you quit) | `y` · `q` to quit |
| gitlogue | Replays git history as animated typing | `gitlogue` in a repo |
| kondo | Deletes build junk (node_modules, .venv) | `kondo ~/Projects` |

## Dotfiles (`~/.config`, repo `s10ege/dotfiles`)
| Task | Command |
|---|---|
| New machine | clone to `~/.config`, then `~/.config/bootstrap.sh` (see README) |
| Fix broken symlinks / share a new skill | `~/.config/link.sh` (or `just -f ~/.config/justfile link`) |
| Update shared CLI tools | `mise up` |
| Install packages | `~/.config/bootstrap.sh` (pacman `packages.txt`, plus `packages-no-omarchy.txt` on a host without Omarchy) |
| Save + push changes to tracked files | `just -f ~/.config/justfile sync "msg"` (`git add` new files first) |
| Gate a new repo with no-mistakes | `just -f ~/.config/justfile nm-init` |
| Add a skill | clone it into `~/.agents/src/`, link its folder into `~/.agents/skills/`, then run `link.sh` |

## VM host (the Mac runs the VM `home-vps`)
Commands run at the Mac unless the row says laptop. `ssh home-vps` and `ssh mac` are aliases in the laptop's own `~/.ssh/config`. SSH runs one way: the Mac has no key into the VM, so at the Mac use `limactl shell`, never `ssh`.

| Task | Command |
|---|---|
| Reach the VM · the Mac (laptop) | `ssh home-vps` · `ssh mac` |
| Is the VM up? | `limactl list` (laptop: `ssh mac limactl list`) |
| Shell on the VM | `limactl shell home-vps` |
| Start (only if `limactl list` says Stopped) | `limactl start home-vps` |
| Stop | `limactl stop home-vps` (`-f` if it hangs) |
| After a power cut | Type the FileVault password at the Mac; the VM starts itself (launchd, `limactl autostart enable`) and is up in 1-2 min. `limactl list` shows Running while autostart is still booting it, so wait the 1-2 min; a second `limactl start` then can collide and leave it Stopped. Start by hand only if it says Stopped. Battery flat: press the power button (this MacBook has no `pmset autorestart`) |
| Planned reboot, no unlock stop | `sudo fdesetup authrestart` (laptop: `ssh -t mac sudo fdesetup authrestart`) |
| Mac never sleeps (lid may close) | `pmset -g \| grep SleepDisabled` shows 1; set at boot by `/Library/LaunchDaemons/local.disablesleep.plist` |
| Battery limit | `bclm read` shows 77 (Intel settles near 80%); `sudo bclm write <n>` changes it and the boot task keeps the new value |
| Check the VM from firstmate (laptop) | `cd ~/Projects/firstmate && bin/fm-on.sh home-vps fm-remote-doctor.sh --backend herdr` |

After a VM reboot the `vm` mate's worker and herdr server stay down until firstmate's next launch repairs them; act only if the doctor complains.

**Update will not boot: use the fallback kernel.** The VM boots `linux-lts` first; plain `linux` is the fallback. Under vz the serial console only logs (`~/.lima/home-vps/serialv.log`), so the GRUB menu needs a display window on the Mac. GRUB waits 5 s. The entry names are checked, but the full recovery has not been rehearsed.
1. `limactl stop -f home-vps`, then `limactl edit home-vps --video` (needs a stopped VM; sets `video.display` to `default`, Lima's documented vz display).
2. `limactl start home-vps`: a window opens on the Mac's desktop. Tap Esc in it from the start until the menu stops counting down.
3. Pick "Advanced options for Arch Linux", then "Arch Linux, with Linux linux" (not the `linux-lts` entry).
4. Once it is up, `limactl stop home-vps`, `limactl edit home-vps --video=false`, `limactl start home-vps`.
