#!/usr/bin/env python3
"""Run: python3 agents/bin/test-firstmate-focus.py
Runs firstmate-focus against a scratch FM_HOME, then claude/statusline.sh on that home.

Manual end-to-end test (live sessions, so not run here):
1. Make two scratch repos under ~/Projects, each with a docs/agents/route.md (`posture: building`),
   then start `firstmate`; both show in its project list.
2. Ask firstmate to start a small worker in the second repo (for example "add a line to README").
3. While it runs, keep chatting about the first repo. The status line shows "focus <first>".
4. When the worker finishes, the chat gets no message about it, and the status line changes in
   place to "focus <first> · waiting: <second> 1 done" (or 1 review when a PR waits).
5. Say "next": firstmate tells that one item and the waiting part of the status line clears.
6. Repeat with "focus off": the next finished worker is told at once.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'agents/bin/firstmate-focus'
STATUSLINE = ROOT / 'claude/statusline.sh'


def run(env, *args):
    return subprocess.run([str(SCRIPT), *args], env=env, text=True, capture_output=True)


def statusline(env):
    payload = {'model': {'display_name': 'Opus'}, 'workspace': {'current_dir': env['HOME']}}
    r = subprocess.run([str(STATUSLINE)], input=json.dumps(payload), env=env, text=True, capture_output=True)
    return re.sub(r'\x1b\[[0-9;]*m', '', r.stdout)


with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    home = t / 'fm'
    for p in ('alpha', 'beta', 'gamma'):
        (home / 'projects' / p).mkdir(parents=True)
    (t / 'bin').mkdir()
    (t / 'bin/firstmate-focus').symlink_to(SCRIPT)
    env = {**os.environ, 'HOME': str(t), 'FM_HOME': str(home), 'PATH': f'{t}/bin:{os.environ["PATH"]}'}
    env.pop('FM_TASK_ID', None)

    # Nothing focused or held: empty line, empty walk.
    assert run(env, 'line').stdout == ''
    assert run(env, 'next').stdout.strip() == 'nothing waits'

    # Only registered projects and known kinds are accepted.
    assert run(env, 'set', 'zeta').returncode == 2
    assert run(env, 'set', '../fm').returncode == 2
    assert run(env, 'hold', 'beta', 'fyi', 'x').returncode == 2
    assert run(env, 'hold', 'beta', 'done').returncode == 2
    assert not (home / 'data/held').exists()

    run(env, 'set', 'alpha')
    assert run(env, 'line').stdout.strip() == 'focus alpha'
    run(env, 'hold', 'beta', 'done', 'beta fix merged https://example.com/pr/1')
    run(env, 'hold', 'gamma', 'decision', 'pick a database')
    run(env, 'hold', 'beta', 'review', 'PR https://example.com/pr/2 waits for merge')
    run(env, 'hold', 'beta', 'done', 'tab\there and\na newline stay one item')
    run(env, 'hold', 'gamma', 'blocked', 'deploy key missing')
    run(env, 'hold', 'gamma', 'decision', 'second question')
    line = 'focus alpha · waiting: gamma 2 decisions 1 blocked, beta 1 review 2 done'
    assert run(env, 'line').stdout.strip() == line, run(env, 'line').stdout
    shown = run(env, 'show').stdout.splitlines()
    assert shown[0] == 'focus: alpha' and len(shown) == 7, shown
    assert shown[5] == 'beta done: beta fix merged https://example.com/pr/1', shown

    # The status line shows the same text in the firstmate session only.
    assert f'⚓ {line}' in statusline(env)
    assert '⚓' not in statusline({**env, 'FM_TASK_ID': 'w1'})
    assert '⚓' not in statusline({k: v for k, v in env.items() if k != 'FM_HOME'})

    # Walk order: decisions, blockers, reviews, finished work, oldest first; a project filter.
    assert run(env, 'next', 'beta').stdout.strip() == 'beta review: PR https://example.com/pr/2 waits for merge'
    walked = [run(env, 'next').stdout.strip() for _ in range(5)]
    assert walked == [
        'gamma decision: pick a database',
        'gamma decision: second question',
        'gamma blocked: deploy key missing',
        'beta done: beta fix merged https://example.com/pr/1',
        'beta done: tab here and a newline stay one item',
    ], walked
    assert run(env, 'next', 'gamma').stdout.strip() == 'nothing waits for gamma'
    assert run(env, 'line').stdout.strip() == 'focus alpha'

    run(env, 'clear')
    assert run(env, 'line').stdout == ''
    assert '⚓' not in statusline(env)

print('ok')
