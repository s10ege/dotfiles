# dotfiles

My setup for two laptops: Omarchy (Arch + Hyprland) and a 2017 Intel MacBook Pro on macOS Ventura 13. `~/.config` is the repo on both. The `.gitignore` is an allowlist, so only the configs listed there are tracked.
Inspired by [kunchenguid/dotfiles](https://github.com/kunchenguid/dotfiles).

## What's here

| Path | Where | What |
|---|---|---|
| `bootstrap.sh` | both | New-machine setup: packages, mise tools, then `link.sh`. `--link-only` skips installs. |
| `link.sh` | both | Symlinks into `~/.claude`, `~/.codex`, `~/.pi`, `~/.no-mistakes`, `~/.bashrc` and the skill dirs. Branches by OS. |
| [`CHEATSHEET.md`](CHEATSHEET.md) | both | Usage guide: every agent command, skill and hook by when you reach for it, then terminal tools, dotfiles tasks and Mac keys |
| `agents/skills/` | both | Repo-owned skills (`route`, `project-setup`, `git`, `dotfiles-sync`, `vps-run`); linked through `~/.agents/skills` into Claude and Codex |
| `agents/bin/` | both | Agent hooks and helpers (see Agent setup). The firstmate launcher and helpers are linked into `~/.local/bin`. |
| `agents/AGENTS.md` | both | Global rules for every coding agent. Linked into Claude, Codex, opencode and Pi. |
| `claude/` | both | Claude Code `settings.json`, statusline and Bash Git guard |
| `codex/` | both | Codex base `config.toml`, `hooks.json` and shared Git guard rules (see Codex config below) |
| `firstmate/` | both | firstmate settings in its home layout: `data/captain.md` preferences and `config/` choices. `agents/bin/firstmate` (linked to `~/.local/bin`) copies them into the scratch home `~/.local/state/firstmate`, registers every `~/Projects` clone with a `docs/agents/route.md`, and starts a session in the `~/Projects/firstmate` clone. |
| `no-mistakes/config.yaml` | both | Global no-mistakes gate config (reviewer: claude, then codex) |
| `bash/bashrc` | both | Linked to `~/.bashrc`. Aliases `cc` (Claude) and `co` (Codex), `y` (yazi), atuin. Uses Omarchy's rc when present, else sets up the few Omarchy defaults itself. Sources the untracked `~/.bashrc.local` for machine-local shortcuts. |
| `mise/config.toml` | both | Every shared CLI tool and its version (agents, gh, node, nvim, starship, atuin, lazygit, just, rg, fd, yazi, herdr, no-mistakes, zoxide, fzf, gitleaks) |
| `wezterm/wezterm.lua` | both | Shared terminal config (Tokyo Night, JetBrainsMono Nerd Font) |
| `nvim/`, `starship.toml`, `git/`, `lazygit/`, `atuin/`, `herdr/` | both | Tool configs, read in place from `~/.config` |
| `hypr/` | Linux | Hyprland (read in place) |
| `packages.txt` | Linux | Extra pacman packages on top of Omarchy |
| `Brewfile` | Mac | Homebrew bash 5, bash-preexec, AeroSpace, WezTerm, Nerd Font. No shared CLIs: Homebrew on Intel is Tier 3 and ends on 2027-09-01. |
| `bash/bash_profile` | Mac | Linked to `~/.bash_profile`, sources `~/.bashrc` (Mac terminals start login shells) |
| `aerospace/aerospace.toml` | Mac | AeroSpace tiling, the Omarchy default Hyprland keys with Option for SUPER (read in place) |
| `justfile` | both | Optional task recipes; `just` comes from mise |

Repo-owned skills live in `agents/skills/`; `link.sh` links each into `~/.agents/skills`, then into both `~/.claude/skills` and `~/.codex/skills`. Existing third-party skills in `~/.agents/skills` stay in place. A real directory with the same name is preserved and reported as skipped.

## New machine

Linux (Omarchy):

```bash
git clone https://github.com/s10ege/dotfiles ~/.config   # on a fresh Omarchy, merge into the existing ~/.config
~/.config/bootstrap.sh   # pacman packages.txt, mise install, link.sh
```

Mac:

```bash
xcode-select --install   # git
git clone https://github.com/s10ege/dotfiles ~/.config
~/.config/bootstrap.sh   # Homebrew + Brewfile, mise install, link.sh
# One-time: make Homebrew bash 5 the login shell (macOS ships bash 3.2)
echo /usr/local/bin/bash | sudo tee -a /etc/shells
chsh -s /usr/local/bin/bash
```

Then open a new terminal (WezTerm), start AeroSpace once and allow it in System Settings > Privacy & Security > Accessibility.

Both, optional:

```bash
just integrations   # herdr agent-state hooks
just nm-init        # no-mistakes gate in every repo with an origin
```

## Agent setup

What to use when, once it is set up: [CHEATSHEET.md](CHEATSHEET.md#agents-what-to-use-when).

`bootstrap.sh` does most of it on both laptops: it clones firstmate, and `link.sh` wires the global rules, hooks and repo skills into Claude and Codex. Then, once per laptop:

1. Log in to `claude` and `codex`, and run `gh auth login`. route and firstmate work through GitHub issues and PRs.
2. Clone Matt Pocock's skills. `route` and `/project-setup` read their stage files by path:

   ```bash
   git clone https://github.com/mattpocock/skills ~/.agents/src/mattpocock-skills
   ```

   To call a stage yourself (say `/to-spec`), link its folder into `~/.agents/skills/` and rerun `link.sh`.
3. Open Codex and trust the hooks in `/hooks`. Codex skips them until then.
4. Run `firstmate` once. It checks its own tools and offers to install what is missing.

**Hooks.** The scripts live in `agents/bin/`, the git guard in `claude/git-guard.sh` and `codex/rules/`. `claude/settings.json` and `codex/hooks.json` wire them. Each script's header has the details; known gaps are under Global hooks below.

| Hook | Runs | What it does |
|---|---|---|
| git guard | before a shell command | Blocks git commands that can wipe another agent's work: `add -A` or `.`, `stash`, `reset --hard`, `clean`, `checkout -- <path>`, `restore` of working files, `commit -a`, `switch --discard-changes`, `push --force` (`--force-with-lease` passes) |
| `usage-guard` | before a spawn or edit | Warns once per session when weekly usage runs ahead of pace. From 95% of the 5-hour window, no new agents: in Claude, non-Opus tickets go to Codex and Opus-level work (Opus and Fable) waits for the reset. From 98%, or 95% of the week, no edits either. See `agents/skills/route/USAGE-GUARD.md` |
| `emdash-guard` | before an edit, commit or `gh pr`/`gh issue` | Blocks text that adds an em dash |
| `secret-guard` | before `git commit` | Scans the staged changes with gitleaks and blocks on a finding |
| `format-after-edit` | after an edit | Formats the edited file with the project's own Biome, when the repo has a Biome config |
| `check-before-finish` | when the agent stops | Runs the `check:` command from the project's route file when there are changes, and sends the agent back on failure |
| `notify-waiting` | when the agent waits for you | Desktop notification, only when you are away |
| `firstmate-session-end` | when a session ends | In firstmate workers only: logs how much the session struggled, so firstmate can pick sessions for `retro` |

herdr's state hook (from `just integrations`) shows each agent in herdr's sidebar. Codex also runs `gh-axi` and `chrome-devtools-axi` at session start for GitHub and browser context; this repo does not install them.

**Updates.** Matt's skills and firstmate stay plain upstream clones that update themselves: Omarchy runs `update-agent-skills` after every system update, and on the Mac `/dotfiles-sync apply` runs it. A desktop notification says when a stage `route` uses has changed (see Skill updates below). A running firstmate picks up new code with `/updatefirstmate`.

**firstmate.** The code is the upstream clone in `~/Projects/firstmate`; never edit it. Its settings are `firstmate/` here. Its working home, `~/.local/state/firstmate`, is scratch that the `firstmate` launcher rebuilds at every start (see `agents/bin/firstmate`). Start it with `firstmate`.

**Add a project.** Clone it into `~/Projects/<name>`, run `/project-setup` in it, and restart `firstmate`. `/project-setup` writes `docs/agents/route.md` (building or live, delivery, check command), the git-ignored state file `.agents/state.md` and `STATUS.md`; rerun it to change a value. For the no-mistakes gate, run `no-mistakes init` in the repo.

## How things fit

- **mise and PATH on Linux.** mise now provides the shared CLIs on both machines, but the pacman/Omarchy copies stay installed on Linux. Interactive shells run `mise activate`, which puts mise's versions first. Non-interactive login shells (ssh commands, the Hyprland session) get Omarchy's PATH, where `/usr/bin` comes before `~/.local/share/mise/shims`, so they keep the pacman copies.
- **Codex config.** Codex writes machine state into `~/.codex/config.toml` (project trust, hook hashes, notices). That file is therefore a real, untracked file, not a link: `link.sh` rebuilds it as `codex/config.toml` (the tracked base) plus the machine tables it finds in the existing file. Change shared Codex settings in `codex/config.toml` and rerun `link.sh`; settings changed inside Codex are overwritten on the next link. `link.sh` links `codex/rules/git-guard.rules` alongside the machine-owned `~/.codex/rules/default.rules`, preserving existing approvals.
- **Global hooks** (`agents/bin/`, wired in `claude/settings.json` and `codex/hooks.json`; test with `python3 agents/bin/test-hooks.py`). `emdash-guard` blocks edits, writes, commit messages and `gh pr`/`gh issue` text that ADD an em dash (new count above old). `secret-guard` runs `gitleaks git --staged` before any `git commit` and fails closed if gitleaks is missing. `notify-waiting` sends notify-send (Linux) or osascript (macOS) only when you are away: screen locked or screensaver running on Omarchy, 5+ minutes without input on the Mac. Notification paths: this hook wins for desktop alerts; herdr's agent state is a passive pane indicator and `agentPushNotifEnabled` pushes to your phone, so neither duplicates a desktop popup and both stay on. Codex gaps: no Notification event, so the alert hangs off `PermissionRequest` and `Stop` (every finished turn) instead; hooks are skipped until trusted in `/hooks`; Codex treats hooks as a guardrail, not enforcement. `emdash-guard` also reads files given by `-F`/`--file`/`--body-file`; it misses stdin bodies and shell-made file edits. `secret-guard` honors `git -C <dir>` and blocks a commit command that also stages, gives `git commit` paths or `-i`/`-o`, or changes directory before the commit (stage in one call, commit in the next); `commit -a` is handled separately.
- **Skill updates.** `agents/bin/update-agent-skills` fast-forwards the Matt Pocock skills clone (`~/.agents/src/mattpocock-skills`) and `~/Projects/firstmate`. It never merges, rebases or discards: a clone with local changes or a diverged branch is left alone and reported. When a skill stage that `route` uses changes, it appends the commits and files to `~/.local/state/agent-skills/stage-changes.txt`. Anything to report goes into one desktop notification. On Omarchy `link.sh` installs it as a post-update hook; on the Mac dotfiles-sync apply runs it.
- **Claude settings** stay a plain link: they are your own choices, and the herdr hook calls its script through `$HOME`, so the file works on both machines. `just integrations` installs only the hook scripts for Claude and Codex so herdr does not add a second, absolute-path hook.
- **nvim theme.** On Omarchy `link.sh` links `nvim/lua/plugins/theme.lua` (untracked) to the current Omarchy theme, and the theme switcher plugins load. Without Omarchy, nvim uses tokyonight-night.

## Daily use

- Edit files here in place. Everything is symlinked, so changes are live.
- `/dotfiles-sync` in Claude or `$dotfiles-sync` in Codex reviews all changes by topic, asks yes/no per group, scans approved hunks with gitleaks, commits and pushes. Tool noise is skipped by default. A subagent proposes equivalents for the other OS; you review them before a separate commit. After pushing, it pulls and applies on the peer over SSH. Use `/dotfiles-sync apply` or `$dotfiles-sync apply` on either laptop to pull and apply incoming changes locally. Run `link.sh` once after first pulling this skill so both agents discover it.
- `just sync "message"` stages changes to tracked files only (`git add -u`), prints what will be committed, then commits and pushes. Add new files with `git add` first. This recipe is for you; agents follow the stage-only-your-own-hunks rule in AGENTS.md.
- For code repos, push with `git push no-mistakes` instead of `git push origin`.
- `ccusage daily` shows Claude, Codex and Pi usage.

## Connect the laptops (Tailscale + SSH)

Perform this setup yourself on both laptops. The repo must be at `~/.config`
with an upstream configured on each. We use ordinary SSH over Tailscale.

1. On Omarchy, install and log in following [Tailscale's Linux instructions](https://tailscale.com/docs/install/linux):

   ```bash
   sudo pacman -S --needed tailscale openssh
   sudo systemctl enable --now tailscaled
   sudo tailscale up
   sudo systemctl enable --now sshd
   ```

2. On the Intel Mac (Ventura 13.7.8), install the [Tailscale macOS app](https://tailscale.com/docs/install/mac), open it, and log into the same tailnet. Enable [Remote Login](https://support.apple.com/guide/mac-help/allow-a-remote-computer-to-access-your-mac-mchlp1066/13.0/mac/13.0) in System Settings > General > Sharing, allowing your account.
3. Exchange public SSH keys in both directions. Reuse an existing key or generate one with `ssh-keygen -t ed25519`. Copy that laptop's `.pub` file contents into `~/.ssh/authorized_keys` on the other, without replacing existing keys. On each destination, run `mkdir -p ~/.ssh`, `chmod 700 ~/.ssh`, and `chmod 600 ~/.ssh/authorized_keys` after adding the key. Never copy the private key. Find each laptop's Tailscale host name or `100.x.y.z` address in the Tailscale device list.
4. On **each** laptop, write the other laptop's SSH destination:

   ```bash
   mkdir -p ~/.config/agents/local
   printf '%s\n' 'username@other-laptop.tailnet-name.ts.net' > ~/.config/agents/local/peer
   ssh username@other-laptop.tailnet-name.ts.net true
   ```

   Replace the example with the peer's actual username and Tailscale name/IP.
   The peer file is gitignored: exactly one line containing `user@host` or an
   SSH config alias, no comments, options or shell syntax. Use letters, digits,
   dots, underscores and hyphens, with one optional `@`; no leading `-`.
   Verify the host-key fingerprint on first connection. SSH must find the key
   without an interactive password prompt (unlock it in your SSH agent).

After a push, the skill invokes the peer's `agents/skills/dotfiles-sync/apply.sh`
with a five-second SSH connection timeout. If the peer is offline, run apply mode
there next time. If SSH connected but apply failed, review the printed error.
The helper refuses local changes and pulls only fast-forward updates. It runs
`link.sh` for link/agent/home-config changes, `mise install` for the mise manifest,
Mac Brewfile installs without upgrades, and only the changed OS's window-manager
reload (AeroSpace validates first). On the Mac it then always runs
`update-agent-skills` (see Skill updates above). It does not install Linux
`packages.txt` automatically. If a command fails after pulling, fix it and rerun the printed
command; another pull has no diff to replay. New home-directory links belong in
`link.sh`, so their introduction selects the link step.

Validate locally with `python3 agents/skills/dotfiles-sync/test.py` (temporary
homes, a bare remote and two clones, with install/reload commands stubbed).
