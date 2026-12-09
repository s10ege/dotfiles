#!/usr/bin/env python3
"""Isolated two-laptop checks; no real home, remote, installs or reloads.
Run: python3 agents/skills/dotfiles-sync/test.py
Push checks execute the skill's Git protocol, not an agent approval conversation.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]
APPLY = Path(__file__).with_name('apply.sh')


def run(args, cwd, env, ok=True):
    result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True)
    if ok:
        assert result.returncode == 0, (args, result.stdout, result.stderr)
    return result


with tempfile.TemporaryDirectory(prefix='.dotfiles-sync-test-', dir=ROOT) as tmp:
    base = Path(tmp)
    env = dict(os.environ, HOME=str(base), GIT_CONFIG_GLOBAL='/dev/null',
               GIT_CONFIG_NOSYSTEM='1', GIT_AUTHOR_NAME='Test',
               GIT_AUTHOR_EMAIL='test@example.invalid', GIT_COMMITTER_NAME='Test',
               GIT_COMMITTER_EMAIL='test@example.invalid')
    bare = base / 'remote.git'
    run(['git', 'init', '--bare', '--initial-branch=main', str(bare)], base, env)
    a = base / 'A' / '.config'
    b = base / 'B' / '.config'
    for repo in (a, b):
        repo.parent.mkdir()
    run(['git', 'clone', str(bare), str(a)], base, env)
    for path in ('bash', 'nvim', 'mise', 'hypr', 'agents/skills/dotfiles-sync', 'agents/bin'):
        (a / path).mkdir(parents=True)
    (a / 'bash/example').write_text('first\n' + 'context\n' * 20 + 'last\n')
    (a / 'nvim/lazy-lock.json').write_text('{}\n')
    (a / 'mise/config.toml').write_text('[tools]\n')
    (a / 'hypr/bindings.conf').write_text('# Linux\n')
    (a / 'README.md').write_text('fixture\n')
    (a / 'link.sh').write_text('#!/bin/bash\nprintf "link\\n" >> "$CALLS"\n')
    shutil.copy2(APPLY, a / 'agents/skills/dotfiles-sync/apply.sh')
    (a / 'agents/bin/update-agent-skills').write_text('#!/bin/bash\nprintf "update-agent-skills\\n" >> "$CALLS"\n')
    (a / 'agents/bin/update-agent-skills').chmod(0o755)
    run(['git', 'add', '--', 'bash', 'nvim', 'mise', 'hypr',
         'agents', 'README.md', 'link.sh'], a, env)
    run(['git', 'commit', '-m', 'Fixture'], a, env)
    run(['git', 'push', '-u', 'origin', 'main'], a, env)
    run(['git', 'clone', str(bare), str(b)], base, env)
    shims = base / 'bin'
    shims.mkdir()
    for name in ('mise', 'hyprctl', 'gitleaks'):
        shim = shims / name
        shim.write_text('''#!/bin/bash
name=${0##*/}
printf '%s' "$name" >> "$CALLS"
printf ' %s' "$@" >> "$CALLS"
printf '\\n' >> "$CALLS"
if [ "$name" = gitleaks ] && [ "${FAIL_SCAN:-}" = 1 ]; then exit 1; fi
''')
        shim.chmod(0o755)
    calls = base / 'calls'
    env.update(PATH=str(shims) + ':' + env['PATH'], CALLS=str(calls), OMARCHY_PATH=str(base))

    def git(*args, repo=a, ok=True):
        return run(['git', *args], repo, env, ok)

    def publish(paths):
        if paths:
            git('add', '--', *paths)
        git('commit', '-m', 'Incoming fixture change')
        git('push')

    # A host without Omarchy has no Hyprland: its hyprctl is not usable, so any call fails.
    headless = base / 'headless-bin'
    headless.mkdir()
    for name in ('mise', 'gitleaks'):
        (headless / name).symlink_to(shims / name)
    (headless / 'hyprctl').write_text('#!/bin/bash\nprintf "hyprctl (missing)\\n" >> "$CALLS"\nexit 127\n')
    (headless / 'hyprctl').chmod(0o755)

    def apply(ok=True, omarchy=True):
        calls.write_text('')
        target_env = dict(env, HOME=str(b.parent))
        if not omarchy:
            target_env.update(OMARCHY_PATH=str(base / 'no-omarchy'),
                              PATH=str(headless) + ':' + env['PATH'])
        result = run(['bash', str(b / 'agents/skills/dotfiles-sync/apply.sh')], b,
                     target_env, ok)
        return calls.read_text().splitlines(), result

    # Initial unexplained index must stop before a commit or push.
    start = git('rev-parse', 'HEAD').stdout
    (a / 'README.md').write_text('unexplained\n')
    git('add', '--', 'README.md')
    assert git('diff', '--cached', '--quiet', ok=False).returncode == 1
    assert git('rev-parse', 'HEAD').stdout == start
    patch = git('diff', '--cached', '--binary').stdout
    patch_file = base / 'patch'
    patch_file.write_text(patch)
    git('apply', '--cached', '-R', str(patch_file))
    (a / 'README.md').write_text('fixture\n')

    # Approve only the first of two hunks, leaving same-file edits and noise.
    text = (a / 'bash/example').read_text().replace('first\n', 'approved\n').replace('last\n', 'skipped\n')
    (a / 'bash/example').write_text(text)
    (a / 'nvim/lazy-lock.json').write_text('{"noise":true}\n')
    diff = git('diff', '--binary', '--', 'bash/example').stdout
    parts = diff.split('@@')
    patch_file.write_text('@@'.join(parts[:3]))
    git('apply', '--cached', '--check', str(patch_file))
    git('apply', '--cached', str(patch_file))
    staged_tree = git('write-tree').stdout
    head = git('rev-parse', 'HEAD').stdout
    staged = git('show', ':bash/example').stdout
    assert staged.startswith('approved\n') and staged.endswith('last\n')
    assert git('diff', '--cached', '--name-only').stdout == 'bash/example\n'
    scan_env = dict(env, FAIL_SCAN='1')
    assert run(['gitleaks', 'git', '--staged', '--redact'], a, scan_env, False).returncode != 0
    assert git('rev-parse', 'HEAD').stdout == head
    run(['gitleaks', 'git', '--staged', '--redact'], a, env)
    assert git('write-tree').stdout == staged_tree and git('rev-parse', 'HEAD').stdout == head
    git('commit', '-m', 'Approve shell change')
    git('push')
    assert 'skipped' in git('diff', '--', 'bash/example').stdout
    assert git('diff', '--', 'nvim/lazy-lock.json').stdout
    assert apply()[0] == ['link']
    assert apply()[0] == []  # No-op repeat.

    # A reviewed untracked addition is staged by patch, not broad git add.
    (a / 'agents/new.md').write_text('approved new file\n')
    addition = git('diff', '--no-index', '--binary', '--', '/dev/null', 'agents/new.md', ok=False)
    assert addition.returncode == 1
    patch_file.write_text(addition.stdout)
    git('apply', '--cached', '--check', str(patch_file))
    git('apply', '--cached', str(patch_file))
    assert git('diff', '--cached', '--name-only').stdout == 'agents/new.md\n'
    run(['gitleaks', 'git', '--staged', '--redact'], a, env)
    git('commit', '-m', 'Approve new agent file')
    git('push')
    assert apply()[0] == ['link']

    (a / 'mise/config.toml').write_text('[tools]\nexample = "1"\n')
    publish(['mise/config.toml'])
    assert apply()[0] == ['mise install']

    (a / 'hypr/bindings.conf').write_text('# Linux reload\n')
    publish(['hypr/bindings.conf'])
    assert apply()[0] == ['hyprctl reload']
    # Without Omarchy there is no post-update hook, so apply runs the skill updater itself.
    (a / 'hypr/bindings.conf').write_text('# Linux reload again\n')
    publish(['hypr/bindings.conf'])
    assert apply(omarchy=False)[0] == ['update-agent-skills']  # No Hyprland reload without Omarchy.
    (a / 'hypr/bindings.conf').write_text('# Linux reload, link and mise\n')
    (a / 'mise/config.toml').write_text('[tools]\nexample = "2"\n')
    (a / 'bash/example').write_text('approved\n')
    publish(['hypr/bindings.conf', 'mise/config.toml', 'bash/example'])
    assert apply(omarchy=False)[0] == ['link', 'mise install', 'update-agent-skills']

    # NUL parsing, deletion and cross-directory rename select both sides.
    newline = a / 'agents' / 'new\nfile.md'
    newline.write_text('new\n')
    publish(['agents/new\nfile.md'])
    assert apply()[0] == ['link']
    git('mv', '--', 'agents/new\nfile.md', 'hypr/renamed.md')
    publish([])
    assert apply()[0] == ['link', 'hyprctl reload']
    git('rm', '--', 'hypr/renamed.md')
    publish([])
    assert apply()[0] == ['hyprctl reload']

    (b / 'README.md').write_text('local work\n')
    assert apply(ok=False)[1].returncode != 0
    (b / 'README.md').write_text('fixture\n')
    git('commit', '--allow-empty', '-m', 'Local divergence', repo=b)
    git('commit', '--allow-empty', '-m', 'Remote divergence')
    git('push')
    assert apply(ok=False)[1].returncode != 0  # Never merge divergent histories.

    # Exercise the real linker only in a fake home and copied repo.
    home = base / 'links'
    repo = home / '.config'
    for directory in ('agents/skills/dotfiles-sync', 'codex', 'opencode'):
        (repo / directory).mkdir(parents=True)
    shutil.copy2(ROOT / 'link.sh', repo / 'link.sh')
    (repo / 'codex/config.toml').write_text('[shared]\nenabled = true\n')
    (home / '.agents/skills/existing').mkdir(parents=True)
    (home / '.codex').mkdir()
    (home / '.codex/config.toml').write_text('[projects."/test"]\ntrust_level = "trusted"\n')
    link_env = dict(env, HOME=str(home))
    run(['bash', str(repo / 'link.sh')], repo, link_env)
    for path in ('.agents/skills/dotfiles-sync', '.claude/skills/dotfiles-sync', '.codex/skills/dotfiles-sync'):
        assert (home / path).resolve() == repo / 'agents/skills/dotfiles-sync'
    assert (home / '.claude/skills/existing').resolve() == home / '.agents/skills/existing'
    assert 'trust_level' in (home / '.codex/config.toml').read_text()
    run(['bash', str(repo / 'link.sh')], repo, link_env)  # Idempotent.
    hook = repo / 'omarchy/hooks/post-update.d/update-agent-skills.hook'
    assert hook.is_symlink(), 'Omarchy host gets the post-update hook'
    shared = home / '.agents/skills/dotfiles-sync'
    shared.unlink()
    shared.mkdir()
    (shared / 'keep').write_text('existing real skill\n')
    result = run(['bash', str(repo / 'link.sh')], repo, link_env)
    assert 'real dir' in result.stdout and (shared / 'keep').is_file()

    # A temporary home without Omarchy: link and bootstrap (installs stubbed) create no Omarchy hook
    # directory or theme link, and bootstrap installs the no-Omarchy package list as well.
    def plain_home(name, omarchy):
        home = base / name
        repo = home / '.config'
        for directory in ('codex', 'opencode', 'nvim/lua/plugins'):
            (repo / directory).mkdir(parents=True)
        (repo / 'agents/bin').mkdir(parents=True)
        for f in ('link.sh', 'bootstrap.sh', 'packages.txt', 'packages-no-omarchy.txt',
                  'agents/bin/install-herdr-hooks', 'agents/bin/install-vps-update-timer'):
            shutil.copy2(ROOT / f, repo / f)
        (repo / 'codex/config.toml').write_text('[shared]\nenabled = true\n')
        theme = home / '.local/state/omarchy/current/theme/neovim.lua'
        theme.parent.mkdir(parents=True)
        theme.write_text('-- theme\n')  # Stale state must not matter without Omarchy.
        stubs = home / 'stubs'
        stubs.mkdir()
        for tool in ('sudo', 'pacman', 'mise', 'git', 'tee', 'systemctl'):
            (stubs / tool).write_text(
                '#!/bin/bash\n'
                'name=${0##*/}; [ "$name" = sudo ] && exec "$@"\n'
                'printf "%s %s\\n" "$name" "$*" >> "$HOME/installs"\n'
                # Real pacman reopens /dev/tty to read targets from "-", which fails with no terminal
                # even under --noconfirm; without --noconfirm it prompts (provider choice, confirmation).
                'if [ "$name" = pacman ]; then\n'
                '  for a in "$@"; do [ "$a" = - ] && { echo "error: failed to reopen stdin for reading" >&2; exit 1; }; done\n'
                '  case " $* " in *" --noconfirm "*) ;; *) echo "error: would prompt" >&2; exit 1;; esac\n'
                'fi\n'
                '[ "$name" = git ] && [ "$1" = clone ] && mkdir -p "${@: -1}"\n'
                'exit 0\n')
            (stubs / tool).chmod(0o755)
        # herdr writes its hook scripts under $HOME; the stub does the same.
        (stubs / 'herdr').write_text(
            '#!/bin/bash\n'
            '[ "$1 $2" = "integration install" ] || exit 0\n'
            'case $3 in\n'
            '  claude) mkdir -p "$HOME/.claude/hooks"; : > "$HOME/.claude/hooks/herdr-agent-state.sh";;\n'
            '  codex) mkdir -p "$HOME/.codex"; : > "$HOME/.codex/herdr-agent-state.sh";;\n'
            'esac\n')
        (stubs / 'herdr').chmod(0o755)
        omarchy_path = base if omarchy else base / 'no-omarchy'
        return repo, dict(env, HOME=str(home), PATH=str(stubs) + ':' + env['PATH'],
                          OMARCHY_PATH=str(omarchy_path))

    repo, plain_env = plain_home('plain', omarchy=False)
    run(['bash', str(repo / 'bootstrap.sh')], repo, plain_env)
    installed = (repo.parent / 'installs').read_text()
    assert 'tailscale' in installed and 'claude-code' in installed and 'yazi' in installed, installed
    assert 'systemctl enable --now vps-update.timer' in installed, 'plain host gets the daily update timer'
    assert not (repo / 'omarchy').exists(), 'no Omarchy hook directory without Omarchy'
    assert not (repo / 'nvim/lua/plugins/theme.lua').exists(), 'no Omarchy theme link without Omarchy'
    assert (repo.parent / '.claude/skills').is_dir(), 'link.sh still ran'
    for hook in ('.claude/hooks/herdr-agent-state.sh', '.codex/herdr-agent-state.sh'):
        assert (repo.parent / hook).is_file(), f'plain host gets {hook}'
    (repo / 'packages-no-omarchy.txt').unlink()
    assert run(['bash', str(repo / 'bootstrap.sh')], repo, plain_env, ok=False).returncode != 0, \
        'a missing package list is fatal'
    repo, omarchy_env = plain_home('omarchy-host', omarchy=True)
    run(['bash', str(repo / 'bootstrap.sh')], repo, omarchy_env)
    installed = (repo.parent / 'installs').read_text()
    assert 'yazi' in installed and 'tailscale' not in installed and 'claude-code' not in installed, installed
    assert 'systemctl' not in installed, 'Omarchy host has its own updater'
    assert (repo / 'omarchy/hooks/post-update.d/update-agent-skills.hook').is_symlink()
    assert (repo / 'omarchy/hooks/post-update.d/update-peer.hook').is_symlink()
    assert (repo / 'nvim/lua/plugins/theme.lua').is_symlink()
    assert not (repo.parent / '.claude/hooks').exists() and not (repo.parent / '.codex/herdr-agent-state.sh').exists(), \
        'Omarchy host leaves herdr hooks to just integrations'

print('PASS: selected-hunk push protocol, staged/scan gates, two-clone apply, Omarchy routing, failures, isolated linking, plain Arch link and bootstrap')
