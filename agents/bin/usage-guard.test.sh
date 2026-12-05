#!/usr/bin/env bash
# Drives usage-guard with fixed usage.json inputs (fake HOME). Run: agents/bin/usage-guard.test.sh
set -u
guard=$(cd "$(dirname "$0")" && pwd)/usage-guard
home=$(mktemp -d); trap 'rm -rf "$home"' EXIT
mkdir -p "$home/.claude/state"
now=$(date +%s); fail=0

# run <five> <week> <week elapsed %> <hook json>; sets rc, out, err
run() {
  jq -n --argjson f "$1" --argjson w "$2" --argjson now "$now" --argjson e "$3" \
    '{five: $f, five_reset: ($now + 3600), week: $w, week_reset: ($now + 604800 - $e * 6048)}' > "$home/.claude/state/usage.json"
  out=$(HOME=$home "$guard" claude <<<"$4" 2>"$home/err"); rc=$?; err=$(<"$home/err")
}
check() { # name condition
  if eval "$2"; then echo "ok   $1"; else echo "FAIL $1 (rc=$rc out=$out err=$err)"; fail=1; fi
}
edit='{"tool_name":"Edit","session_id":"s1"}'
sonnet='{"tool_name":"Agent","session_id":"s1","tool_input":{"model":"sonnet","prompt":"ticket"}}'
opus='{"tool_name":"Agent","session_id":"s1","tool_input":{"model":"opus","prompt":"ticket"}}'

run 10 60 40 "$edit";   check "pace warn when ahead" '[ $rc = 0 ] && [[ $out == *"ahead of an even pace"* ]]'
run 10 60 40 "$edit";   check "pace warn once per session" '[ $rc = 0 ] && [ -z "$out" ]'
run 10 60 40 '{"tool_name":"Edit","session_id":"s2"}'; check "pace warn again in a new session" '[[ $out == *"ahead of an even pace"* ]]'
run 10 30 40 '{"tool_name":"Edit","session_id":"s3"}'; check "no warn when behind pace" '[ $rc = 0 ] && [ -z "$out" ]'
run 96 30 40 "$sonnet"; check "95% non-Opus spawn goes to Codex" '[ $rc = 2 ] && [[ $err == *"Codex"* ]]'
run 96 30 40 "$opus";   check "95% Opus spawn waits for reset" '[ $rc = 2 ] && [[ $err == *"Spawn nothing new"* ]]'
run 96 30 40 "$edit";   check "95% edits still allowed" '[ $rc = 0 ]'
run 99 30 40 "$edit";   check "98% edit stop" '[ $rc = 2 ] && [[ $err == *"5-hour usage 99%"* ]]'
run 99 30 40 "$sonnet"; check "98% spawn stop (no Codex overflow)" '[ $rc = 2 ] && [[ $err == *"Spawn nothing new"* ]]'
run 50 30 40 "$sonnet"; check "below 95% spawn allowed" '[ $rc = 0 ]'
run 10 96 40 "$edit";   check "7-day 95% hard stop" '[ $rc = 2 ] && [[ $err == *"7-day"* ]]'
exit $fail
