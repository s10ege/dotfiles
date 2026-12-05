#!/usr/bin/env python3
"""Run: python3 agents/skills/project-setup/test.py
Executes format-after-edit and check-before-finish with hook JSON in scratch git repos.
Biome is a stub script in node_modules/.bin that records its arguments.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]
FORMAT = ROOT / 'agents/bin/format-after-edit'
CHECK = ROOT / 'agents/bin/check-before-finish'


def hook(script, payload):
    return subprocess.run([str(script)], input=json.dumps(payload), text=True, capture_output=True)


def repo(base, name):
    r = base / name
    r.mkdir()
    subprocess.run(['git', 'init', '-q', str(r)], check=True)
    (r / 'a.ts').write_text('x\n')
    return r


def add_biome(r):
    (r / 'biome.json').write_text('{}')
    b = r / 'node_modules/.bin'
    b.mkdir(parents=True)
    (b / 'biome').write_text(f'#!/bin/sh\necho "$@" >> "{r}/biome.log"\n')
    (b / 'biome').chmod(0o755)


with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)

    # format-after-edit: Biome present formats only the edited file (Claude and Codex payloads).
    r = repo(base, 'with')
    add_biome(r)
    hook(FORMAT, {'cwd': str(r), 'tool_name': 'Edit', 'tool_input': {'file_path': str(r / 'a.ts')}})
    log = (r / 'biome.log').read_text()
    assert log.strip() == f'format --write --no-errors-on-unmatched {r}/a.ts', log
    (r / 'biome.log').unlink()
    patch = '*** Begin Patch\n*** Update File: a.ts\n@@\n-x\n+y\n*** End Patch'
    hook(FORMAT, {'cwd': str(r), 'tool_name': 'apply_patch', 'tool_input': {'command': patch}})
    assert f'{r}/a.ts' in (r / 'biome.log').read_text()

    # Biome absent: config without binary, and no config at all, do nothing.
    r = repo(base, 'without')
    res = hook(FORMAT, {'cwd': str(r), 'tool_input': {'file_path': str(r / 'a.ts')}})
    assert res.returncode == 0 and res.stdout == ''
    r = repo(base, 'noconfig')
    add_biome(r)
    (r / 'biome.json').unlink()
    hook(FORMAT, {'cwd': str(r), 'tool_input': {'file_path': str(r / 'a.ts')}})
    assert not (r / 'biome.log').exists()

    # check-before-finish
    def with_route(name, line):
        r = repo(base, name)
        (r / 'docs/agents').mkdir(parents=True)
        (r / 'docs/agents/route.md').write_text(f'posture: building\n{line}\n')
        return r

    r = with_route('pass', 'check: true')
    res = hook(CHECK, {'cwd': str(r), 'stop_hook_active': False})
    assert res.returncode == 0 and res.stdout == '', res

    r = with_route('fail', 'check: echo BOOM; exit 1')
    res = hook(CHECK, {'cwd': str(r), 'stop_hook_active': False})
    out = json.loads(res.stdout)
    assert res.returncode == 0 and out['decision'] == 'block' and 'BOOM' in out['reason'], res

    res = hook(CHECK, {'cwd': str(r), 'stop_hook_active': True})
    assert res.returncode == 0 and res.stdout == '', 'loop guard'

    # No GNU timeout on PATH (macOS): the check still runs, so only a real failure blocks.
    bare = base / 'bare-bin'
    bare.mkdir()
    for tool in ('bash', 'cat', 'git', 'jq', 'sed', 'head', 'tail'):
        (bare / tool).symlink_to(shutil.which(tool))
    def hook_bare(payload):
        return subprocess.run([str(CHECK)], input=json.dumps(payload), text=True, capture_output=True,
                              env=dict(os.environ, PATH=str(bare)))
    res = hook_bare({'cwd': str(with_route('mac-pass', 'check: true'))})
    assert res.returncode == 0 and res.stdout == '', res
    out = json.loads(hook_bare({'cwd': str(r)}).stdout)
    assert 'BOOM' in out['reason'], out

    r = with_route('nocheck', 'delivery: local')
    assert hook(CHECK, {'cwd': str(r)}).stdout == ''
    r = repo(base, 'noroute')
    assert hook(CHECK, {'cwd': str(r)}).stdout == ''

    # Clean worktree: nothing changed, check is not run.
    r = with_route('clean', 'check: exit 1')
    env = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
    subprocess.run(['git', '-C', str(r), 'add', '-A'], check=True)
    subprocess.run(['git', '-C', str(r), 'commit', '-qm', 'x'], check=True, env=env)
    assert hook(CHECK, {'cwd': str(r)}).stdout == ''

print('ok')
