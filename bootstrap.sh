#!/usr/bin/env bash
# New-machine setup for Arch, with or without Omarchy. Safe to rerun.
# Usage: ./bootstrap.sh [--link-only]
set -euo pipefail
c=$(cd "$(dirname "$0")" && pwd -P)

if [ "${1:-}" != "--link-only" ]; then
  # Without Omarchy (a headless agent host) packages-no-omarchy.txt adds the agent toolchain.
  lists=("$c/packages.txt")
  omarchy=false
  [ -d "${OMARCHY_PATH:-/usr/share/omarchy}" ] && omarchy=true
  $omarchy || lists+=("$c/packages-no-omarchy.txt")
  # Targets go as arguments, not "-": pacman reopens /dev/tty for stdin targets and fails without a terminal.
  # --noconfirm takes pacman's defaults (provider choices, confirmation).
  # A plain assignment keeps grep's status, so a missing list stops the script under set -e.
  list=$(grep -hvE '^[[:space:]]*(#|$)' "${lists[@]}")
  mapfile -t pkgs <<<"$list"
  sudo pacman -S --needed --noconfirm "${pkgs[@]}"
  # Without Omarchy there is no `just integrations` step, so install the herdr hooks the agents' SessionStart runs.
  $omarchy || "$c/agents/bin/install-herdr-hooks"
  # Likewise the daily upgrade timer: Omarchy has its own updater.
  $omarchy || "$c/agents/bin/install-vps-update-timer"

  # No Omarchy: mise is not preinstalled.
  if ! command -v mise >/dev/null; then
    curl -fsSL https://mise.run | sh
    PATH="$HOME/.local/bin:$PATH"
  fi
  mise install
  # firstmate stays an untouched upstream clone; agents/bin/firstmate runs it with a local home.
  [ -d ~/Projects/firstmate ] || git clone https://github.com/kunchenguid/firstmate ~/Projects/firstmate
  # Matt Pocock's skills: route and /project-setup read their stage files by path.
  [ -d ~/.agents/src/mattpocock-skills ] || git clone https://github.com/mattpocock/skills ~/.agents/src/mattpocock-skills
fi

"$c/link.sh"
