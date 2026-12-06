#!/usr/bin/env bash
# New-machine setup for Arch, with or without Omarchy. Safe to rerun.
# Usage: ./bootstrap.sh [--link-only]
set -euo pipefail
c=$(cd "$(dirname "$0")" && pwd -P)

if [ "${1:-}" != "--link-only" ]; then
  # Without Omarchy (a headless agent host) packages-no-omarchy.txt adds the agent toolchain.
  lists=("$c/packages.txt")
  [ -d "${OMARCHY_PATH:-/usr/share/omarchy}" ] || lists+=("$c/packages-no-omarchy.txt")
  # Targets go as arguments, not "-": pacman reopens /dev/tty for stdin targets and fails without a terminal.
  # --noconfirm takes pacman's defaults (provider choices, confirmation).
  mapfile -t pkgs < <(grep -hvE '^[[:space:]]*(#|$)' "${lists[@]}")
  sudo pacman -S --needed --noconfirm "${pkgs[@]}"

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
