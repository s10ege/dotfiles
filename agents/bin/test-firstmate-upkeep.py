#!/usr/bin/env python3
"""Run: python3 agents/bin/test-firstmate-upkeep.py
Runs firstmate-upkeep against a scratch FM_HOME and a stub gh on PATH.
"""
import json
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
    # session upsert: same id keeps one line with the latest count
    run(env, 'session', 'u1', '1'); run(env, 'session', 'u1', '4')
    log = home / 'data/retro-sessions.log'
    assert log.read_text().splitlines().count('u1 4') == 1 and 'u1 1' not in log.read_text()

    # session-end hook: silent without FM_TASK_ID, counts errors with it
    END = SCRIPT.parent / 'firstmate-session-end'
    tr = t / 'tr.jsonl'
    tr.write_text('{"is_error": true}\n{"is_error":false}\n{"is_error":true}\n')

    def hook(e):
        return subprocess.run([str(END)], input=json.dumps({'transcript_path': str(tr)}),
                              env=e, text=True, capture_output=True)
    before = log.read_text()
    assert hook(env).returncode == 0 and log.read_text() == before
    assert hook({**env, 'FM_TASK_ID': 'w9'}).returncode == 0 and 'w9 2' in log.read_text().splitlines()
    hook({**env, 'FM_TASK_ID': 'w9'})
    assert log.read_text().count('w9 ') == 1

    # launcher: appends the system prompt only when the daily check is due
    h = t / 'h'
    (h / '.config/agents').mkdir(parents=True)
    (h / '.config/agents/bin').symlink_to(SCRIPT.parent)
    (h / '.config/firstmate/data').mkdir(parents=True)
    (h / 'Projects/firstmate').mkdir(parents=True)
    (t / 'bin/claude').write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$@"\n')
    (t / 'bin/claude').chmod(0o755)
    lenv = {**env, 'HOME': str(h), 'FM_HOME': str(h / '.local/state/firstmate'), 'FM_NOW': '500000'}

    def launch():
        return subprocess.run([str(SCRIPT.parent / 'firstmate'), 'x'], env=lenv, text=True, capture_output=True)
    r = launch()
    assert '--append-system-prompt' in r.stdout and 'daily check is due' in r.stdout and r.stdout.endswith('x\n'), r
    run(lenv, 'daily-done')
    r = launch()
    assert '--append-system-prompt' not in r.stdout and 'x' in r.stdout, r
print('ok')
