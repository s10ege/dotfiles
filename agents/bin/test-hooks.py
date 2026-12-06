#!/usr/bin/env python3
"""Run: python3 agents/bin/test-hooks.py
Feeds hook JSON to emdash-guard, secret-guard and notify-waiting. Git runs in a temporary repo.
The em dash is built from its code point so this file never contains one.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

BIN = Path(__file__).resolve().parent
D = '\u2014'
GITLEAKS = shutil.which('gitleaks')


def hook(name, payload, env=None, cwd=None):
    return subprocess.run([str(BIN / name)], input=json.dumps(payload), text=True,
                          capture_output=True, env=env, cwd=cwd)


def tool(name, **inp):
    return {'tool_name': name, 'tool_input': inp}


with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    existing = base / 'existing.md'
    existing.write_text(f'old {D} line\nother\n')
    clean = base / 'clean.md'
    clean.write_text('plain\n')

    emdash = [
        # (payload, blocked)
        (tool('Write', file_path=str(clean), content=f'a {D} b'), True),
        (tool('Write', file_path=str(base / 'new.md'), content=f'a {D} b'), True),
        (tool('Write', file_path=str(existing), content=f'old {D} line\nmore\n'), False),
        (tool('Write', file_path=str(existing), content=f'old {D} line\nnew {D} line\n'), True),
        (tool('Edit', file_path=str(existing), old_string='other', new_string='changed'), False),
        (tool('Edit', file_path=str(existing), old_string=f'old {D} line', new_string=f'old {D} lines'), False),
        (tool('Edit', file_path=str(existing), old_string='other', new_string=f'x {D} y'), True),
        (tool('MultiEdit', file_path='f', edits=[{'old_string': 'a', 'new_string': f'b{D}'}]), True),
        (tool('MultiEdit', file_path='f', edits=[{'old_string': 'a', 'new_string': 'b'}]), False),
        (tool('apply_patch', command=f'*** Begin Patch\n*** Update File: f\n@@\n-x\n+y {D} z\n*** End Patch'), True),
        (tool('apply_patch', command=f'*** Begin Patch\n*** Update File: f\n@@\n ctx {D}\n-x\n+y\n*** End Patch'), False),
        (tool('Bash', command=f'git commit -m "fix {D} thing"'), True),
        (tool('Bash', command='git commit -m "fix thing"'), False),
        (tool('Bash', command=f'git \\\ncommit -m "fix {D} thing"'), True),
        (tool('Bash', command=f'gh pr create --body "a {D} b"'), True),
        (tool('Bash', command=f'gh issue comment 3 --body "a {D} b"'), True),
        (tool('Bash', command=f'echo "{D}" | wc -c'), False),
    ]
    (base / 'body.md').write_text(f'text {D} dash\n')
    (base / 'okbody.md').write_text('text\n')
    for cmd, blocked in [
        ('git commit -F body.md', True), ('git commit -F okbody.md', False),
        ('gh pr create --body-file body.md', True), ('gh issue create --body-file=body.md', True),
        ('gh pr create -F "body.md"', True), ('gh pr create --body-file okbody.md', False),
        ('gh pr create --body-file -', False),
    ]:
        emdash.append((dict(tool('Bash', command=cmd), cwd=str(base)), blocked))
    for payload, blocked in emdash:
        r = hook('emdash-guard', payload)
        assert r.returncode == (2 if blocked else 0), (payload, r.returncode, r.stderr)
    print(f'emdash-guard: {len(emdash)} cases ok')

    # secret-guard needs a repo; skip the scanner cases when gitleaks is missing.
    env = dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')
    repo = base / 'repo'
    repo.mkdir()
    git = lambda *a: subprocess.run(['git', *a], cwd=repo, env=env, check=True, capture_output=True)
    git('init', '-q')
    commit = {'tool_name': 'Bash', 'tool_input': {'command': 'git commit -m x'}, 'cwd': str(repo)}
    other = dict(commit, tool_input={'command': 'git status'})
    assert hook('secret-guard', other, cwd=repo).returncode == 0

    def allowed(cmds):
        for cmd in cmds:
            r = hook('secret-guard', dict(commit, tool_input={'command': cmd}), cwd=repo)
            assert r.returncode == 0, (cmd, r.stderr)
    # Not commits: they pass without gitleaks and without a scan.
    no_commit = ['git push origin ci-fix', 'git log -- .github/workflows/ci.yml', 'git restore --staged ci.env']
    allowed(no_commit)
    # The scan sees only the current index of one repo, so these block before any scan.
    unsafe = [
        'git add leak.txt && git commit -m x', 'git stage leak.txt; git commit -m x',
        'git rm -q --cached ok.txt && git commit -m x', 'git apply --cached p.diff && git commit -m x',
        'git commit -m x leak.txt', 'git commit -m x -- leak.txt', 'git commit -o -m x leak.txt',
        'git commit -qi -m x', 'git commit --only -m x', 'git commit --pathspec-from-file=list -m x',
        f'cd {repo} && git commit -m x', f'pushd {repo} && git commit -m x',
        f'git -C {repo} -C . commit -m x', f'git -c a.b=c -C {repo} commit -m x',
        f'git commit -m x; git -C {base} commit -m y',
        'GIT_INDEX_FILE=/tmp/index git commit -m x', 'git --git-dir=.git commit -m x',
        'bash -c "git add leak.txt && git commit -m x"',
        'git commit \\\n -m x leak.txt', 'git commit -m x \\\n -- leak.txt',
    ]
    for cmd in unsafe:
        r = hook('secret-guard', dict(commit, tool_input={'command': cmd}), cwd=repo)
        assert r.returncode == 2 and 'commit in the next' in r.stderr, (cmd, r.returncode, r.stderr)
    print(f'secret-guard: {len(unsafe)} stage-or-move-and-commit commands block')
    if GITLEAKS:
        (repo / 'ok.txt').write_text('nothing secret\n')
        git('add', 'ok.txt')
        assert hook('secret-guard', commit, cwd=repo).returncode == 0
        git('reset', '-q')
        # Fake AWS key assembled at runtime so no scanner flags this file.
        (repo / 'leak.txt').write_text('aws_access_key_id = AKIA' + 'IOSFODNN7ZQRTXPL\n'
                                       'aws_secret_access_key = "wJalrXUtnFEMI/K7MDENG/bPxRfiCY' + 'QWERTYKEYAB"\n')
        git('add', 'leak.txt')
        r = hook('secret-guard', commit, cwd=repo)
        assert r.returncode == 2, (r.stdout, r.stderr)
        allowed(no_commit)
        git('reset', '-q')
        git('add', 'leak.txt')
        elsewhere = dict(commit, cwd=str(base), tool_input={'command': f'git -C {repo} commit -m x'})
        assert hook('secret-guard', elsewhere, cwd=base).returncode == 2, 'git -C must scan that repo'
        # The commit's own -C picks the scanned repo, also across a line continuation or via ~ and $HOME.
        home = dict(os.environ, HOME=str(base))
        tilde = ['git -C ~/repo commit -m x', 'git -C "$HOME/repo" commit -m x']
        for cmd in [f'git -C {base} status && git -C {repo} commit -m x', f'git -C {repo} \\\n commit -m x', *tilde]:
            r = hook('secret-guard', dict(elsewhere, tool_input={'command': cmd}), home, base)
            assert r.returncode == 2 and 'gitleaks flagged' in r.stderr, (cmd, r.stderr)
        git('reset', '-q')
        assert hook('secret-guard', elsewhere, cwd=base).returncode == 0
        for cmd in tilde:
            r = hook('secret-guard', dict(elsewhere, tool_input={'command': cmd}), home, base)
            assert r.returncode == 0, (cmd, r.stderr)
        home.pop('SECRET_GUARD_UNSET', None)
        r = hook('secret-guard', dict(elsewhere, tool_input={'command': 'git -C "$SECRET_GUARD_UNSET/repo" commit -m x'}),
                 home, base)
        assert r.returncode == 2 and 'cannot enter' in r.stderr, 'other shell variables still fail closed'
        allowed(['git commit -m "docs: git add -p and git rm tips"', 'git commit -m x 2>&1 | tail -1',
                 'git commit --author "A <a@example.invalid>" -m x && git push',
                 "git commit -m \"$(cat <<'EOF'\nfix: thing\nEOF\n)\"",
                 'git commit --amend --no-edit', 'git log --grep commit',
                 f'git -C {repo} commit -m x && git -C {repo} push', 'git commit -m x && cd ..'])
        print('secret-guard: clean commit passes, staged secret blocks, non-commits skip the scan')
    else:
        print('secret-guard: NOT VERIFIED, gitleaks missing')

    # notify-waiting: fake notify-send on PATH records calls.
    bindir = base / 'fakebin'
    bindir.mkdir()
    log = base / 'notified'
    (bindir / 'notify-send').write_text(f'#!/bin/sh\necho "$@" >> {log}\n')
    (bindir / 'notify-send').chmod(0o755)
    nenv = dict(os.environ, PATH=f'{bindir}:{os.environ["PATH"]}')
    hook('notify-waiting', {'message': 'hi'}, dict(nenv, NOTIFY_WAITING_AWAY='0'))
    assert not log.exists(), 'must stay quiet while present'
    subprocess.run([str(BIN / 'notify-waiting'), 'Claude'], input='{"message":"need you"}', text=True,
                   env=dict(nenv, NOTIFY_WAITING_AWAY='1'), check=True)
    assert 'need you' in log.read_text()
    print('notify-waiting: silent when present, fires when away')

    # Headless host: no notify-send. Even when forced "away" the hook stays quiet (it exits before any lock-screen check).
    bare = base / 'barebin'
    bare.mkdir()
    for n in ('bash', 'jq', 'pgrep'):
        (bare / n).symlink_to(shutil.which(n))
    r = subprocess.run([str(BIN / 'notify-waiting'), 'Claude'], input='{"message":"need you"}', text=True,
                       capture_output=True, env=dict(PATH=str(bare), NOTIFY_WAITING_AWAY='1'))
    assert r.returncode == 0 and r.stderr == '', (r.returncode, r.stderr)
    r = subprocess.run([str(BIN / 'notify-waiting'), 'Claude'], input='{"message":"need you"}', text=True,
                       capture_output=True, env=dict(PATH=str(bare)))
    assert r.returncode == 0 and r.stderr == '', (r.returncode, r.stderr)
    print('notify-waiting: quiet and clean without notify-send')
# Wiring: a repeated event key in a hooks file makes the JSON loader keep only the last one.
def no_duplicate_keys(pairs):
    keys = [k for k, _ in pairs]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    assert not dup, f'duplicate keys {dup}'
    return dict(pairs)


REPO = BIN.parent.parent
for f in ('claude/settings.json', 'codex/hooks.json'):
    wiring = json.loads((REPO / f).read_text(), object_pairs_hook=no_duplicate_keys)
stop = [h['command'] for g in wiring['hooks']['Stop'] for h in g['hooks']]
assert any('check-before-finish' in c for c in stop) and any('notify-waiting' in c for c in stop), stop
print('wiring: no repeated keys; Codex Stop runs check-before-finish and notify-waiting')

# Codex's -axi SessionStart hooks are optional tools: a host without them (the plain Arch VM) stays quiet,
# while a host that has them keeps their exit status.
tools = ('gh-axi', 'chrome-devtools-axi')
axi = {t: h['command'] for g in wiring['hooks']['SessionStart'] for h in g['hooks'] for t in tools if t in h['command']}
assert list(axi) == list(tools), axi
with tempfile.TemporaryDirectory() as tmp:
    empty, present = Path(tmp, 'empty'), Path(tmp, 'present')
    empty.mkdir()
    present.mkdir()
    for tool_name, cmd in axi.items():
        r = subprocess.run(['/bin/sh', '-c', cmd], capture_output=True, text=True, env=dict(PATH=str(empty)))
        assert r.returncode == 0 and r.stderr == '', (cmd, r.returncode, r.stderr)
        (present / tool_name).write_text('#!/bin/sh\nexit 3\n')
        (present / tool_name).chmod(0o755)
        r = subprocess.run(['/bin/sh', '-c', cmd], capture_output=True, text=True, env=dict(PATH=str(present)))
        assert r.returncode == 3, (cmd, r.returncode)
print('wiring: the -axi SessionStart hooks no-op when the tool is missing and pass its status when present')
print('all hook tests passed')
