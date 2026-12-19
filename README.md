# dotfiles

My setup for Omarchy (Arch + Hyprland). `~/.config` is the repo. The `.gitignore` is an allowlist, so only the configs listed there are tracked.
Inspired by [kunchenguid/dotfiles](https://github.com/kunchenguid/dotfiles).

## What's here

| Path | What |
|---|---|
| `bootstrap.sh` | New-machine setup: packages, mise tools, then `link.sh`. `--link-only` skips installs. |
| `link.sh` | Symlinks into `~/.claude`, `~/.codex`, `~/.pi`, `~/.gemini`, `~/.no-mistakes`, `~/.local/bin`, `~/.bashrc` and the skill dirs. |
| [`CHEATSHEET.md`](CHEATSHEET.md) | Usage guide: every agent command, skill and hook by when you reach for it, then terminal tools and dotfiles tasks |
| `agents/skills/` | Repo-owned skills (`route`, `project-setup`, `git`, `dotfiles-sync`, `vps-run`); linked through `~/.agents/skills` into Claude, Codex and Antigravity |
| `agents/bin/` | Agent hooks and helpers (see Agent setup). The firstmate launcher and helpers are linked into `~/.local/bin`. |
| `agents/AGENTS.md` | Global rules for every coding agent. Linked into Claude, Codex, opencode, Pi and Antigravity. |
| `claude/` | Claude Code `settings.json`, statusline and Bash Git guard |
| `codex/` | Codex base `config.toml`, `hooks.json` and shared Git guard rules (see Codex config below) |
| `firstmate/` | firstmate settings in its home layout: `data/captain.md` preferences and `config/` choices. `agents/bin/firstmate` (linked to `~/.local/bin`) copies them into the scratch home `~/.local/state/firstmate`, registers every `~/Projects` clone with a `docs/agents/route.md`, and starts a session in the `~/Projects/firstmate` clone. |
| `no-mistakes/config.yaml` | Global no-mistakes gate config (reviewer: claude, then codex) |
| `bash/bashrc` | Linked to `~/.bashrc`. Aliases `cc` (Claude) and `co` (Codex), `y` (yazi), atuin. Uses Omarchy's rc when present, else sets up the few Omarchy defaults itself. Sources the untracked `~/.bashrc.local` for machine-local shortcuts. |
| `mise/config.toml` | Every shared CLI tool and its version (node, python, uv, nvim, starship, atuin, lazygit, just, rg, fd, yazi, no-mistakes, zoxide, fzf, gitleaks, ffmpeg, ccusage, anthropic-cli, tasks-axi, treehouse). The agents, `gh` and `herdr` come from pacman (the packages lists). |
| `nvim/`, `starship.toml`, `git/`, `lazygit/`, `atuin/`, `herdr/` | Tool configs, read in place from `~/.config` |
| `hypr/` | Hyprland (read in place) |
| `omarchy/plugins/s10ege.idle/`, `omarchy/branding/screensaver.txt`, `foot/screensaver-messi.ini`, `bin/` | Messi screensaver on Omarchy: the idle plugin (a clone of Omarchy's) starts it after idle and stops it on lock or input; `bin/` holds its scripts, linked into `~/.local/bin` by `link.sh` |
| `packages.txt` | Extra pacman packages for every host (on Omarchy they come on top of Omarchy's own) |
| `packages-no-omarchy.txt` | Agent toolchain for a host without Omarchy; `bootstrap.sh` adds it only there |
| `justfile` | Optional task recipes; `just` comes from mise |

Repo-owned skills live in `agents/skills/`; `link.sh` links each into `~/.agents/skills`, then into `~/.claude/skills`, `~/.codex/skills` and `~/.gemini/config/skills` (Antigravity's global skills dir, read by both its App and `agy` CLI). Existing third-party skills in `~/.agents/skills` stay in place. A real directory with the same name is preserved and reported as skipped.

## New machine

```bash
git clone https://github.com/s10ege/dotfiles ~/.config   # on a fresh Omarchy, merge into the existing ~/.config
~/.config/bootstrap.sh   # pacman packages.txt, mise install, link.sh
```

A host without Omarchy (the headless VM) needs one-time steps first: see [A plain Arch host](#a-plain-arch-host-the-vm).

Optional:

```bash
just integrations   # herdr agent-state hooks (bootstrap installs the Claude and Codex ones on a host without Omarchy)
just nm-init        # no-mistakes gate in every repo with an origin
```

## Agent setup

What to use when, once it is set up: [CHEATSHEET.md](CHEATSHEET.md#agents-what-to-use-when).

`bootstrap.sh` does most of it: it clones firstmate and Matt Pocock's skills (`route` and `/project-setup` read their stage files by path), and `link.sh` wires the global rules, hooks and repo skills into Claude and Codex. Then, once:

1. Log in to `claude` and `codex`, and run `gh auth login`. route and firstmate work through GitHub issues and PRs.
2. Open Codex and trust the hooks in `/hooks`. Codex skips them until then.
3. Run `firstmate` once. It checks its own tools and offers to install what is missing.

To call one of Matt's stages yourself (say `/to-spec`), link its folder into `~/.agents/skills/` and rerun `link.sh`.

**Hooks.** The scripts live in `agents/bin/`, the git guard in `claude/git-guard.sh` and `codex/rules/`; `claude/settings.json` and `codex/hooks.json` wire them. What each does: [CHEATSHEET, While agents work](CHEATSHEET.md#while-agents-work); known gaps are under Global hooks below.

herdr's state hook (from `just integrations`, or from bootstrap on a host without Omarchy) shows each agent in herdr's sidebar. Codex also runs `gh-axi` and `chrome-devtools-axi` at session start for GitHub and browser context; this repo does not install them, and the hook does nothing where one is missing.

**Updates.** Matt's skills and firstmate stay plain upstream clones that update themselves: Omarchy runs `update-agent-skills` after every system update, and without Omarchy `/dotfiles-sync apply` and the daily `vps-update` run it. A desktop notification says when a stage `route` uses has changed (see Skill updates below). A running firstmate picks up new code with `/updatefirstmate`.

**firstmate.** The code is the upstream clone in `~/Projects/firstmate`; never edit it. Its settings are `firstmate/` here. Its working home, `~/.local/state/firstmate`, is scratch that the `firstmate` launcher rebuilds at every start (see `agents/bin/firstmate`). Start it with `firstmate`. Your project priority order goes in the untracked `~/.config/agents/local/priorities.md`; the launcher copies it in and firstmate orders "what needs me today" by it.

**Add a project.** Clone it into `~/Projects/<name>`, run `/project-setup` in it, and restart `firstmate`. `/project-setup` writes `docs/agents/route.md` (building or live, delivery, check command), the git-ignored state file `.agents/state.md` and `STATUS.md`, and moves CI to the project's own runner on home-vps; rerun it to change a value. For the no-mistakes gate, run `no-mistakes init` in the repo.

## How things fit

- **mise and PATH.** mise provides the shared CLIs, but the pacman/Omarchy copies stay installed. On both hosts, interactive shells run `mise activate`, which puts mise's versions first. Non-interactive login shells (ssh commands, the Hyprland session) get Omarchy's PATH, where `/usr/bin` comes before `~/.local/share/mise/shims`, so they keep the pacman copies. On the VM a plain SSH command gets no mise shims at all; firstmate builds its own PATH there.
- **Codex config.** Codex writes machine state into `~/.codex/config.toml` (project trust, hook hashes, notices). That file is therefore a real, untracked file, not a link: `link.sh` rebuilds it as `codex/config.toml` (the tracked base) plus the machine tables it finds in the existing file. Change shared Codex settings in `codex/config.toml` and rerun `link.sh`; settings changed inside Codex are overwritten on the next link. `link.sh` links `codex/rules/git-guard.rules` alongside the machine-owned `~/.codex/rules/default.rules`, preserving existing approvals.
- **Global hooks** (`agents/bin/`, wired in `claude/settings.json` and `codex/hooks.json`; test with `python3 agents/bin/test-hooks.py`). `emdash-guard` blocks edits, writes, commit messages and `gh pr`/`gh issue` text that ADD an em dash (new count above old). `secret-guard` runs `gitleaks git --staged` before any `git commit` and fails closed if gitleaks is missing. `notify-waiting` sends notify-send only when you are away: screen locked or screensaver running on Omarchy. Notification paths: this hook wins for desktop alerts; herdr's agent state is a passive pane indicator and `agentPushNotifEnabled` pushes to your phone, so neither duplicates a desktop popup and both stay on. Codex gaps: no Notification event, so the alert hangs off `PermissionRequest` and `Stop` (every finished turn) instead; hooks are skipped until trusted in `/hooks`; Codex treats hooks as a guardrail, not enforcement. `emdash-guard` also reads files given by `-F`/`--file`/`--body-file`; it misses stdin bodies and shell-made file edits. `secret-guard` honors `git -C <dir>` and blocks a commit command that also stages, gives `git commit` paths or `-i`/`-o`, or changes directory before the commit (stage in one call, commit in the next); `commit -a` is handled separately.
- **Skill updates.** `agents/bin/update-agent-skills` fast-forwards the Matt Pocock skills clone (`~/.agents/src/mattpocock-skills`) and `~/Projects/firstmate`. It never merges, rebases or discards: a clone with local changes or a diverged branch is left alone and reported. When a skill stage that `route` uses changes, it appends the commits and files to `~/.local/state/agent-skills/stage-changes.txt`. Anything to report is printed and, where `notify-send` exists, sent as one desktop notification. On Omarchy `link.sh` installs it as a post-update hook; without Omarchy dotfiles-sync apply and the daily `vps-update` run it (and `vps-update` reports a clone it skipped or left alone as a failed `skills` step).
- **Claude settings** stay a plain link: they are your own choices, and the herdr hook calls its script through `$HOME`, so the file works on any machine. `just integrations` installs only the hook scripts for Claude and Codex so herdr does not add a second, absolute-path hook.
- **nvim theme.** On Omarchy `link.sh` links `nvim/lua/plugins/theme.lua` (untracked) to the current Omarchy theme, and the theme switcher plugins load. Without Omarchy, nvim uses tokyonight-night.

## Daily use

- Edit files here in place. Everything is symlinked, so changes are live.
- `/dotfiles-sync` in Claude or `$dotfiles-sync` in Codex reviews all changes by topic, asks yes/no per group, scans approved hunks with gitleaks, commits and pushes. Tool noise is skipped by default. After pushing, it pulls and applies on the peer over SSH. Use `/dotfiles-sync apply` or `$dotfiles-sync apply` on either machine to pull and apply incoming changes locally. Run `link.sh` once after first pulling this skill so both agents discover it.
- `just sync "message"` stages changes to tracked files only (`git add -u`), prints what will be committed, then commits and pushes. Add new files with `git add` first. This recipe is for you; agents follow the stage-only-your-own-hunks rule in AGENTS.md.
- For code repos, push with `git push no-mistakes` instead of `git push origin`.
- `ccusage daily` shows Claude, Codex and Pi usage.

## A plain Arch host (the VM)

A headless Arch host without Omarchy gets the agent half of these dotfiles: `bootstrap.sh` installs `packages.txt` plus `packages-no-omarchy.txt`, and every Omarchy-only step (Hyprland reload, Omarchy post-update hook, nvim theme link, `scraper-chromium` link) is skipped there because `/usr/share/omarchy` (or `$OMARCHY_PATH`) is absent. The host is the Lima VM `home-vps` on an Intel Mac, driven from the Omarchy laptop through firstmate's remote mode. It is the `/dotfiles-sync` peer: the laptop's `agents/local/peer` names it, and the VM has no peer file.

1. **Create the VM on the Mac** (Lima, flags per ticket #24 in `s10ege/dotfiles`). `--plain` mounts nothing from the Mac home and forwards no ports, which matters for an agent box that runs with bypass permissions. Lima prints an Intel/vz kernel warning on older Macs; the first boot is the real test (`--vm-type=qemu` is the fallback).

   ```bash
   limactl create --name=home-vps --vm-type=vz --cpus=4 --memory=8 --disk=100 --plain template:archlinux
   limactl start home-vps && limactl autostart enable home-vps   # autostart at login (start-at-login is deprecated)
   limactl shell home-vps
   ```

   Once autostart is enabled, `limactl start` goes through launchd, and starting the VM by hand while the login autostart is still starting it can stop it. Run `limactl list` first and start by hand only if the VM is stopped.

   The `--plain` Arch guest already has a 512 MB swapfile and `sshd` enabled, and its home is `/home/<user>.guest`.

   Everything below runs inside the VM as its normal user. Upgrade first with `sudo pacman -Syu`, then add the fallback kernel, zram swap and a boot menu that waits:

   ```bash
   sudo pacman -S --needed linux-lts zram-generator
   printf '[zram0]\nzram-size = ram / 2\ncompression-algorithm = zstd\nswap-priority = 100\n' | sudo tee /etc/systemd/zram-generator.conf
   sudo sed -i 's/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=5/' /etc/default/grub
   sudo grub-mkconfig -o /boot/grub/grub.cfg
   ```

   `linux-lts` is required: GRUB lists it first, so it is the default boot entry and plain `linux` is the fallback, picked from the boot menu (it waits 5 s). zram swap (half of RAM, zstd) takes effect only after a reboot that follows the full upgrade, because the running kernel's modules are gone after the upgrade.

2. **Add Omarchy's signed package repo, once.** It carries `claude-code`, `herdr` and `omarchy-keyring`, which Arch does not. Using it outside Omarchy is unofficial, so keep it after Arch's repos: pacman prefers the first repo for a name, so Omarchy's rebuilt base packages never shadow Arch's. The signing key comes from Omarchy's own Web Key Directory (never a keyserver) and is pinned by fingerprint:

   ```bash
   printf '\n[omarchy]\nServer = https://pkgs.omarchy.org/stable/$arch\n' | sudo tee -a /etc/pacman.conf
   export GNUPGHOME=$(mktemp -d)
   gpg --batch --auto-key-locate clear,nodefault,wkd --locate-external-keys pkgs@omarchy.org
   gpg --batch --export 40DFB630FF42BCFFB047046CF0134EE680CAC571 > "$GNUPGHOME/omarchy.gpg"
   sudo pacman-key --add "$GNUPGHOME/omarchy.gpg"
   sudo pacman-key --lsign-key 40DFB630FF42BCFFB047046CF0134EE680CAC571
   gpgconf --kill all; rm -rf "$GNUPGHOME"; unset GNUPGHOME
   sudo pacman -Syu
   ```

   The `gpg` line must print the pinned fingerprint and a second key, "Omarchy Package Signing Key (2026)" (fingerprint starting `0C370F6E`); stop on any other key. Do not sign the 2026 key: it signs no packages yet, packages are still signed by the pinned key `40DFB630FF42BCFFB047046CF0134EE680CAC571`, and `omarchy-keyring` keeps both keys maintained. Only the pinned key gets `--lsign-key`.

3. **Tailscale and SSH.** A Lima guest has no inbound address from the Mac, so the VM joins the tailnet and the laptop reaches it by its Tailscale name.

   ```bash
   sudo pacman -S --needed tailscale openssh
   sudo systemctl enable --now tailscaled sshd
   sudo tailscale up --hostname=home-vps   # open the printed login link and approve the device
   ```

4. **SSH keys, one way only: laptop to VM.** On the laptop, reuse a key or run `ssh-keygen -t ed25519`, then append its `.pub` line to the VM's `~/.ssh/authorized_keys` without replacing existing keys (`mkdir -p ~/.ssh; chmod 700 ~/.ssh; chmod 600 ~/.ssh/authorized_keys`). Never copy a private key. The VM gets no key into the laptop and no peer file, so a compromised agent box cannot reach the laptop. From the laptop, verify the host-key fingerprint on first connect, and let SSH find the key without a password prompt (unlock it in your agent):

   ```
   # laptop ~/.ssh/config (the Lima guest user is the Mac account name)
   Host home-vps
       HostName home-vps
       User <mac-user>

   Host mac
       HostName <mac-tailscale-name>
       User <mac-user>
   ```

   ```bash
   mkdir -p ~/.config/agents/local
   printf '%s\n' 'home-vps' > ~/.config/agents/local/peer
   ssh home-vps true
   ```

   The peer file is gitignored: exactly one line with `user@host` or an SSH config alias, no comments, options or shell syntax (letters, digits, dots, underscores and hyphens, one optional `@`, no leading `-`).

5. **Clone the dotfiles and bootstrap** (inside the VM; the repo is public, so no login is needed yet):

   ```bash
   sudo pacman -S --needed git base-devel
   rmdir ~/.config 2>/dev/null   # an empty directory blocks the clone
   git clone https://github.com/s10ege/dotfiles ~/.config
   ~/.config/bootstrap.sh
   ```

   Bootstrap installs `packages.txt` and `packages-no-omarchy.txt` (agent toolchain: git, base-devel, openssh, tailscale, tmux, jq, github-cli, openai-codex, omarchy-keyring, claude-code, herdr) with no terminal and no prompts, taking pacman's defaults. It then installs herdr's agent-state hook scripts (what `just integrations` does on the laptop; the agents' SessionStart hooks call them), installs mise, runs `mise install` and runs `link.sh`. mise supplies the rest of the shared CLIs, including firstmate's two npm/binary requirements: `tasks-axi` (`npm:tasks-axi`) and `treehouse` (`github:kunchenguid/treehouse`). It also clones firstmate into `~/Projects/firstmate`, the remote code root; firstmate's own doctor checks the host and links its entrypoint (`bin/fm-on.sh <host> fm-remote-doctor.sh --fix`, see `docs/remote-secondmates.md` in that clone).

6. **The logins only you can do**, in the VM: `claude` and `codex` login, `gh auth login`, the Tailscale approval from step 3, and Codex's `/hooks` trust (see Agent setup). Credentials stay on the VM; none are copied from the laptop.

**Updates.** Bootstrap installs a system timer, `vps-update.timer` (`agents/bin/install-vps-update-timer`; rerun it if the units change). Every day at 04:00 London time (`Persistent`, so a missed run happens at the next boot) it runs `agents/bin/vps-update` as the normal user: a full `sudo -n pacman -Syu` with both package lists, `mise upgrade` and `update-agent-skills`. It never reboots. `herdr` is held back, because the laptop attaches to this host's herdr server and a version mismatch fails every spawn with `protocol_mismatch`. It moves only when the laptop's Omarchy update runs `agents/bin/update-peer` (a post-update hook that `link.sh` installs), which starts the second unit, `vps-update-herdr.service` (the same run with `--herdr`), on the peer over SSH and prints the run's result line, or says the run did not start (with the peer's error) when `last.txt` still holds an earlier run's line. The run belongs to systemd there, so closing the laptop's update terminal or losing the link does not interrupt pacman; if the peer is offline the hook prints one line and the next Omarchy update retries. Check `systemctl list-timers vps-update.timer` and `journalctl -u 'vps-update*'`. Each run writes one line to `~/.local/state/vps-update/last.txt`, first `failed: run did not finish` and, when the run ends, `ok` or `failed: <steps>` (a skill clone that was skipped or left alone counts as a failed `skills` step), followed by `; reboot needed` (the running kernel's modules are gone) and `; fm-remote herdr stale, restart when idle` (the upgrade left the `fm-remote` herdr server on the old binary) as they apply. On the laptop `bash/bashrc` prints that line when it is not plain `ok`, or when an `ok` line is more than two days old: the line comes from a cache that `update-peer --status` refreshes over SSH in the background (when it is over 10 minutes old, each attempt capped at 15 seconds, and retried by the next terminal while the VM is unreachable), so a new terminal never waits. The `reboot needed` and `herdr stale` lines stay until the next run, even after you have rebooted or restarted the server; the timestamp shows their age. The stale server is only reported: firstmate's `fm-remote-doctor.sh` has no stale-binary repair, and its server restart goes through launchd on macOS only. Nothing here stops a herdr server. Test with `agents/bin/test-vps-update`.

## Syncing with a peer

After a push, `/dotfiles-sync` invokes the peer's `agents/skills/dotfiles-sync/apply.sh`
over SSH with a five-second connection timeout. If the peer is offline, run apply mode
there next time. If SSH connected but apply failed, review the printed error.
The helper refuses local changes and pulls only fast-forward updates. It runs
`link.sh` for link/agent/home-config changes, `mise install` for the mise manifest
and, on Omarchy only, `hyprctl reload` for Hyprland changes. Without Omarchy it then
always runs `update-agent-skills` (see Skill updates above). It does not install
`packages.txt` or `packages-no-omarchy.txt` automatically. If a command fails after pulling, fix it and rerun the printed
command; another pull has no diff to replay. New home-directory links belong in
`link.sh`, so their introduction selects the link step.

Validate locally with `python3 agents/skills/dotfiles-sync/test.py` (temporary
homes, a bare remote and two clones, with install/reload commands stubbed).
