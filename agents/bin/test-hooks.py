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
        git('reset', '-q')
        git('add', 'leak.txt')
        elsewhere = dict(commit, cwd=str(base), tool_input={'command': f'git -C {repo} commit -m x'})
        assert hook('secret-guard', elsewhere, cwd=base).returncode == 2, 'git -C must scan that repo'
        git('reset', '-q')
        assert hook('secret-guard', elsewhere, cwd=base).returncode == 0
        print('secret-guard: clean commit passes, staged secret blocks')
    else:
        print('secret-guard: NOT VERIFIED, gitleaks missing')

    # notify-waiting: fake notify-send on PATH records calls.
    bindir = base / 'fakebin'
    bindir.mkdir()
    log = base / 'notified'
    for n in ('notify-send', 'osascript'):
        (bindir / n).write_text(f'#!/bin/sh\necho "$@" >> {log}\n')
        (bindir / n).chmod(0o755)
    nenv = dict(os.environ, PATH=f'{bindir}:{os.environ["PATH"]}')
    hook('notify-waiting', {'message': 'hi'}, dict(nenv, NOTIFY_WAITING_AWAY='0'))
    assert not log.exists(), 'must stay quiet while present'
    subprocess.run([str(BIN / 'notify-waiting'), 'Claude'], input='{"message":"need you"}', text=True,
                   env=dict(nenv, NOTIFY_WAITING_AWAY='1'), check=True)
    assert 'need you' in log.read_text()
    print('notify-waiting: silent when present, fires when away')
print('all hook tests passed')
