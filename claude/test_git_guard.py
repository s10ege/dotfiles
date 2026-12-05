#!/usr/bin/env python3
"""Run: python3 claude/test_git_guard.py
Checks every TABLE command against the Claude hook and, with `codex execpolicy check`,
against the Codex rules. execpolicy check matches one argv and does not split shell
scripts the way Codex does at run time, so rows with shell syntax are hook-only (None).
"""
import json
from pathlib import Path
import shlex
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / 'claude/git-guard.sh'
RULES = ROOT / 'codex/rules/git-guard.rules'
CODEX = shutil.which('codex')

B, A = 'block', 'allow'
GAP = 'gap'  # Codex allows what the hook blocks; listed as a known gap in git-guard.rules.

TABLE = [  # command, Claude hook, Codex rules
    # Blocked before this change.
    ('git add -A', B, B),
    ('git add .', B, B),
    ('git add --all', B, B),
    ('git add -- .', B, B),
    ('git add ./', B, B),
    ('git add -A.txt', B, GAP),
    ('git add -vA own.txt', B, GAP),
    ('git add own.txt .', B, GAP),
    ('git add "weird;name" .', B, GAP),
    ('git stash', B, B),
    ('git stash list', B, B),
    ('git reset --hard', B, B),
    ('git reset HEAD --hard', B, GAP),
    ('git checkout -- .', B, B),
    ('git checkout .', B, B),
    ('git co -- .', B, B),
    ('git clean -fd', B, B),
    ('git -C /tmp add -A', B, GAP),
    ('git -C/tmp add .', B, GAP),
    ('git -C "" add -A', B, GAP),
    ('git --git-dir=/tmp/repo reset --hard', B, GAP),
    ('git --work-tree /tmp -c color.ui=false checkout -- .', B, GAP),
    ('git -C "directory with (parentheses)" clean -fd', B, GAP),
    ('git --no-pager --literal-pathspecs add -A', B, GAP),
    ('env GIT_CONFIG_GLOBAL=/dev/null git clean -fd', B, GAP),
    ('/usr/bin/git stash pop', B, GAP),
    ('true && git add -A', B, None),
    ('git status; git clean -fd', B, None),
    ('git status\ngit add .', B, None),
    ('bash -c "git reset --hard"', B, None),
    ('echo $(git clean -fd)', B, None),
    # Commit with -a in any spelling.
    ('git commit -a', B, B),
    ('git commit -am msg', B, B),
    ('git commit -am "a message"', B, B),
    ('git commit -a -m msg', B, B),
    ('git commit --all -m msg', B, B),
    ('git ci -am msg', B, B),
    ('git commit -m msg -a', B, GAP),
    ('git commit -qam msg', B, GAP),
    ('git -C /tmp commit -am msg', B, GAP),
    # Restore that touches the working tree.
    ('git restore .', B, B),
    ('git restore -- own.txt', B, B),
    ('git restore --worktree own.txt', B, B),
    ('git restore -W own.txt', B, B),
    ('git restore --staged --worktree own.txt', B, B),
    ('git restore --worktree --staged own.txt', B, B),
    ('git restore -SW own.txt', B, B),
    ('git restore own.txt', B, GAP),
    ('git restore --source HEAD own.txt', B, GAP),
    ('git restore --source=HEAD own.txt', B, GAP),
    # Checkout of paths.
    ('git checkout -- own.txt', B, B),
    ('git co -- own.txt', B, B),
    ('git checkout main -- own.txt', B, GAP),
    # Forced checkout, same effect as a forced switch.
    ('git checkout -f main', B, B),
    ('git checkout --force main', B, B),
    ('git co -f main', B, B),
    ('git checkout main -f', B, GAP),
    ('git checkout -qf main', B, GAP),
    # Switch that discards changes.
    ('git switch --discard-changes main', B, B),
    ('git switch --force main', B, B),
    ('git switch -f main', B, B),
    ('git switch main -f', B, GAP),
    ('git switch main --discard-changes', B, GAP),
    # Force push.
    ('git push --force', B, B),
    ('git push -f', B, B),
    ('git push --force origin task', B, B),
    ('git push -f origin task', B, B),
    ('git push origin main --force', B, GAP),
    ('git push -uf origin task', B, GAP),
    ('git push origin +task', B, GAP),
    ('git push origin +HEAD:main', B, GAP),
    ('git push -u origin "+task"', B, GAP),
    # Backslash-newline continues the command, as in bash.
    ('git push origin main \\\n --force', B, None),
    ('git push \\\n --force origin main', B, None),
    ('git commit \\\n -am msg', B, None),
    ('git reset \\\n --hard', B, None),
    ('git commit \\\n -m msg', A, None),
    # Allowed.
    ('git status --porcelain=v1 -z', A, A),
    ('git add own.txt', A, A),
    ('git add -- "path with spaces"', A, A),
    ('git add -- -A.txt', A, A),
    ('git apply --cached --check patch', A, A),
    ('git apply --cached patch', A, A),
    ('git diff --cached --binary', A, A),
    ('git reset --soft HEAD~1', A, A),
    ('git -C /tmp status', A, A),
    ('git -c color.ui=false add own.txt', A, A),
    ('git --git-dir /tmp/repo --work-tree=/tmp diff', A, A),
    ('git log -10 --format=%s', A, A),
    ('echo harmless', A, A),
    ('git commit -m msg', A, A),
    ('git commit -m "add a feature"', A, A),
    ('git commit -m "- added docs"', A, A),
    ('git commit --amend --no-edit', A, A),
    ('git commit --allow-empty -m msg', A, A),
    ('git commit -uall -m msg', A, A),
    ('git ci -m msg', A, A),
    ('git restore --staged own.txt', A, A),
    ('git restore --staged -- own.txt', A, A),
    ('git restore -S own.txt', A, A),
    ('git restore --staged .', A, A),
    ('git checkout main', A, A),
    ('git checkout -b task', A, A),
    ('git checkout -b task --', A, A),
    ('git co main', A, A),
    ('git checkout -b fix', A, A),
    ('git checkout -bfix', A, A),
    ('git checkout main own.txt', A, A),  # Known gap in both layers.
    ('git switch main', A, A),
    ('git switch -', A, A),
    ('git switch -c task', A, A),
    ('git switch -cfeature', A, A),
    ('git push --force-with-lease', A, A),
    ('git push --force-with-lease origin task', A, A),
    ('git push --force-with-lease=task origin task', A, A),
    ('git push -u origin task', A, A),
    ('git push origin HEAD:main', A, A),
    ('git push no-mistakes', A, A),
]

for command, hook, codex in TABLE:
    assert codex != GAP or hook == B, command
    result = subprocess.run(['bash', str(GUARD)], text=True, capture_output=True,
                            input=json.dumps({'tool_input': {'command': command}}))
    assert result.returncode == (2 if hook == B else 0), (command, hook, result.stderr)
    if CODEX and codex:
        result = subprocess.run([CODEX, 'execpolicy', 'check', '--rules', str(RULES),
                                 '--', *shlex.split(command)],
                                text=True, capture_output=True, check=True)
        forbidden = json.loads(result.stdout).get('decision') == 'forbidden'
        assert forbidden == (codex == B), (command, codex, result.stdout)
broken = subprocess.run(['bash', str(GUARD)], text=True, capture_output=True, input='{broken')
assert broken.returncode == 2

if not CODEX:
    print('NOT VERIFIED: Codex execpolicy CLI unavailable')
print(f'PASS: {len(TABLE)} commands against the Claude hook'
      + ('' if not CODEX else ' and the Codex rules'))
