#!/usr/bin/env bash
# Drives usage-guard with fixed usage.json and Codex rollout inputs (fake HOME). Run: agents/bin/usage-guard.test.sh
set -u
guard=$(cd "$(dirname "$0")" && pwd)/usage-guard
home=$(mktemp -d); trap 'rm -rf "$home"' EXIT
rollout=$home/.codex/sessions/2026/01/01/rollout.jsonl
mkdir -p "$home/.claude/state" "$(dirname "$rollout")"
now=$(date +%s); fail=0

# hook <claude|codex> <hook json>; sets rc, out, err
hook() { out=$(HOME=$home "$guard" "$1" <<<"$2" 2>"$home/err"); rc=$?; err=$(<"$home/err"); }
# run <five> <week> <week elapsed %> <hook json>: Claude reads usage.json
run() {
  jq -n --argjson f "$1" --argjson w "$2" --argjson now "$now" --argjson e "$3" \
    '{five: $f, five_reset: ($now + 3600), week: $w, week_reset: ($now + 604800 - $e * 6048)}' > "$home/.claude/state/usage.json"
  hook claude "$4"
}
# codex <five> <week> <week elapsed %> <hook json>: Codex reads the newest rollout; integer percents
codex() {
  jq -nc --argjson f "$1" --argjson w "$2" --argjson now "$now" --argjson e "$3" \
    '{payload: {rate_limits: {primary: {used_percent: $f, resets_at: ($now + 3600)},
      secondary: {used_percent: $w, resets_at: ($now + 604800 - $e * 6048)}}}}' > "$rollout"
  hook codex "$4"
}
check() { # name condition
  if eval "$2"; then echo "ok   $1"; else echo "FAIL $1 (rc=$rc out=$out err=$err)"; fail=1; fi
}
edit='{"tool_name":"Edit","session_id":"s1"}'
sonnet='{"tool_name":"Agent","session_id":"s1","tool_input":{"model":"sonnet","prompt":"ticket"}}'
opus='{"tool_name":"Agent","session_id":"s1","tool_input":{"model":"opus","prompt":"ticket"}}'
fable='{"tool_name":"Agent","session_id":"s1","tool_input":{"model":"claude-fable-5-2","prompt":"ticket"}}'
fablelabel='{"tool_name":"Agent","session_id":"s1","tool_input":{"model":"sonnet","prompt":"ticket model:fable"}}'
proj=$home/proj; mkdir -p "$proj/docs/agents"; git -C "$proj" init -q; : > "$proj/docs/agents/route.md"
plain=$home/plain; mkdir -p "$plain"; git -C "$plain" init -q
inproj=$(jq -c --arg c "$proj" '. + {cwd: $c}' <<<"$sonnet")
noproj=$(jq -c --arg c "$plain" '. + {cwd: $c}' <<<"$sonnet")

run 10 60 40 "$edit";   check "pace warn when ahead" '[ $rc = 0 ] && [[ $out == *"ahead of an even pace"* ]]'
run 10 60 40 "$edit";   check "pace warn once per session" '[ $rc = 0 ] && [ -z "$out" ]'
run 10 60 40 '{"tool_name":"Edit","session_id":"s2"}'; check "pace warn again in a new session" '[[ $out == *"ahead of an even pace"* ]]'
run 10 30 40 '{"tool_name":"Edit","session_id":"s3"}'; check "no warn when behind pace" '[ $rc = 0 ] && [ -z "$out" ]'
run 96 30 40 "$sonnet"; check "95% non-Opus spawn goes to Codex" '[ $rc = 2 ] && [[ $err == *"Codex"* ]]'
run 96 30 40 "$opus";   check "95% Opus spawn waits for reset" '[ $rc = 2 ] && [[ $err == *"Spawn nothing new"* ]]'
run 96 30 40 "$fable";  check "95% Fable model waits for reset" '[ $rc = 2 ] && [[ $err == *"Spawn nothing new"* ]]'
run 96 30 40 "$fablelabel"; check "95% model:fable label waits for reset" '[ $rc = 2 ] && [[ $err == *"Spawn nothing new"* ]]'
run 96 30 40 "$inproj"; check "route project: state section wording" '[ $rc = 2 ] && [[ $err == *".agents/state.md"* && $err == *"Run /route in <repo> to resume <effort>."* && $err == "route:"* && $err != *session-handoff* ]]'
run 99 30 40 "$inproj"; check "route project: 98% state section wording" '[[ $err == *".agents/state.md"* && $err != *session-handoff* ]]'
run 10 96 40 "$inproj"; check "route project: 7-day state section wording" '[[ $err == *".agents/state.md"* && $err != *session-handoff* ]]'
run 99 30 40 "$noproj"; check "no route file: generic wording" '[ $rc = 2 ] && [[ $err == *"write down where you stopped"* && $err != *state.md* && $err != *session-handoff* ]]'
run 96 30 40 "$edit";   check "95% edits still allowed" '[ $rc = 0 ]'
run 99 30 40 "$edit";   check "98% edit stop" '[ $rc = 2 ] && [[ $err == *"5-hour usage 99%"* ]]'
run 99 30 40 "$sonnet"; check "98% spawn stop (no Codex overflow)" '[ $rc = 2 ] && [[ $err == *"Spawn nothing new"* ]]'
run 50 30 40 "$sonnet"; check "below 95% spawn allowed" '[ $rc = 0 ]'
run 10 96 40 "$edit";   check "7-day 95% hard stop" '[ $rc = 2 ] && [[ $err == *"7-day"* ]]'
run 96 60 40 '{"tool_name":"Agent","session_id":"s4","tool_input":{"model":"sonnet"}}'
run 10 60 40 '{"tool_name":"Edit","session_id":"s4"}'; check "pace warn not used up by a blocked call" '[ $rc = 0 ] && [[ $out == *"ahead of an even pace"* ]]'
jq -n --argjson now "$now" '{five: 10, five_reset: "", week: 30, week_reset: ($now + 604800 - 40 * 6048)}' > "$home/.claude/state/usage.json"
hook claude "$edit";    check "empty five_reset keeps the week columns" '[ $rc = 0 ]'
codex 10 60 40 '{"tool_name":"apply_patch","session_id":"c1"}'; check "codex pace warn" '[ $rc = 0 ] && [[ $out == *"ahead of an even pace"* ]]'
codex 10 96 40 '{"tool_name":"apply_patch","session_id":"c2"}'; check "codex 7-day 95% hard stop" '[ $rc = 2 ] && [[ $err == *"7-day usage 96%"* ]]'
codex 96 30 40 '{"tool_name":"spawn_agent","session_id":"c3"}'; check "codex 95% spawn stop" '[ $rc = 2 ] && [[ $err == *"Spawn nothing new"* ]]'
codex 96 30 40 '{"tool_name":"apply_patch","session_id":"c3"}'; check "codex 95% edits still allowed" '[ $rc = 0 ]'
exit $fail
