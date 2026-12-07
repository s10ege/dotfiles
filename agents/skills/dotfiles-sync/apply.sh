#!/usr/bin/env bash
# Pull dotfiles and apply only incoming paths.
set -euo pipefail
export PATH="$HOME/.local/share/mise/shims:$HOME/.local/bin:$PATH"
cd "$HOME/.config"
if [ -n "$(git status --porcelain=v1)" ]; then
  echo 'dotfiles-sync: checkout has local changes; review them before apply.' >&2
  exit 1
fi
old=$(git rev-parse HEAD)
git pull --ff-only
new=$(git rev-parse HEAD)
printf 'dotfiles-sync: %s -> %s\n' "$old" "$new"
git diff --name-status "$old" "$new"
paths=$(mktemp)
trap 'rm -f "$paths"' EXIT
# Treat renames as deletion + addition so both paths select their needed actions.
git diff --no-renames --name-only -z "$old" "$new" > "$paths"
link=false
mise=false
hypr=false
while IFS= read -r -d '' path; do
  case "$path" in
    link.sh|bash/*|agents/*|claude/*|codex/*|no-mistakes/*) link=true ;;
  esac
  case "$path" in
    mise/config.toml) mise=true ;;
    hypr/*) hypr=true ;;
  esac
done < "$paths"
run() {
  printf 'Running:'
  printf ' %q' "$@"
  printf '\n'
  if "$@"; then
    printf 'Completed: %s\n' "$1"
  else
    echo "dotfiles-sync: command failed; fix and rerun it (incoming range $old..$new)." >&2
    exit 1
  fi
}
# Omarchy presence decides every Omarchy-only step (same check as link.sh and bootstrap.sh).
omarchy=false
[ -d "${OMARCHY_PATH:-/usr/share/omarchy}" ] && omarchy=true
ran=false
if "$link"; then run bash "$HOME/.config/link.sh"; ran=true; fi
if "$mise"; then run mise install; ran=true; fi
if "$hypr" && "$omarchy"; then run hyprctl reload; ran=true; fi
if ! "$ran"; then echo 'dotfiles-sync: no install/link/reload steps needed.'; fi
# Omarchy runs this after each update; without Omarchy there is no such hook, so run it here.
u="$HOME/.config/agents/bin/update-agent-skills"
if ! "$omarchy" && [ -x "$u" ]; then run bash "$u"; fi
