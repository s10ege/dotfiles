#!/usr/bin/env python3
"""Run: python3 agents/bin/test-firstmate-upkeep.py
Runs firstmate-upkeep against a scratch FM_HOME and a stub gh on PATH.
"""
import os
from pathlib import Path
import subprocess
import tempfile

SCRIPT = Path(__file__).resolve().parent / 'firstmate-upkeep'
GH = '''#!/usr/bin/env bash
echo "$@" >> "$GH_LOG"
case "$1 $2" in
  "label list") cat "$GH_LABELS" ;;
  "label create") ;;
  "issue list") echo "$GH_OPEN" ;;
  "repo view") echo o/r ;;
esac
'''


def run(env, *args):
    return subprocess.run([str(SCRIPT), *args], env=env, text=True, capture_output=True)


with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    home = t / 'home'
    (t / 'bin').mkdir()
    (t / 'bin/gh').write_text(GH)
    (t / 'bin/gh').chmod(0o755)
    (t / 'labels').write_text('bug\n')
    env = {**os.environ, 'FM_HOME': str(home), 'PATH': f'{t}/bin:{os.environ["PATH"]}',
           'GH_LOG': str(t / 'log'), 'GH_LABELS': str(t / 'labels'), 'GH_OPEN': '2', 'FM_NOW': '100000'}

    # daily check
    r = run(env, 'daily-due'); assert r.returncode == 0 and r.stdout.strip() == 'due', r
    run(env, 'daily-done')
    r = run({**env, 'FM_NOW': str(100000 + 86400)}, 'daily-due'); assert r.returncode == 1, r
    r = run({**env, 'FM_NOW': str(100000 + 86401)}, 'daily-due'); assert r.returncode == 0, r

    # status
    for name, posture, lines in (('big', 'live', 151), ('small', 'building', 150), ('nostatus', 'live', None)):
        p = t / 'proj' / name
        (p / 'docs/agents').mkdir(parents=True)
        (p / 'docs/agents/route.md').write_text(f'# Route\nposture: {posture}\n')
        if lines:
            (p / 'STATUS.md').write_text('x\n' * lines)
        (home / 'projects').mkdir(parents=True, exist_ok=True)
        (home / 'projects' / name).symlink_to(p)
    r = run(env, 'status')
    assert sorted(r.stdout.splitlines()) == ['big live 151 OVER', 'small building 150 ok'], r.stdout

    # room: creates the missing label, 2 open is room, 3 is full
    r = run(env, 'room', 'o/r'); assert r.returncode == 0 and r.stdout.strip() == 'room 2', r
    assert 'label create suggestion -R o/r' in (t / 'log').read_text()
    (t / 'labels').write_text('suggestion\n'); (t / 'log').write_text('')
    r = run({**env, 'GH_OPEN': '3'}, 'room', str(t)); assert r.returncode == 1 and r.stdout.strip() == 'full 3', r
    assert 'label create' not in (t / 'log').read_text()

    # retro-pick: needs 5 sessions, picks the most struggling, resets
    for i, n in enumerate([0, 2, 5, 1]):
        run(env, 'session', f's{i}', str(n))
    assert run(env, 'retro-pick').returncode == 1
    run(env, 'session', 's4', '0')
    r = run(env, 'retro-pick'); assert r.stdout.strip() == 's2', r
    assert run(env, 'retro-pick').returncode == 1
    for i in range(5):
        run(env, 'session', f'q{i}', '0')
    assert run(env, 'retro-pick').returncode == 1  # nobody struggled
    assert (home / 'data/retro-sessions.log').read_text() == ''
print('ok')
