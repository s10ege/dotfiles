#!/bin/bash
# Register one repo's GitHub Actions self-hosted runner on home-vps (run it there).
# usage: register-runner.sh <owner/repo> <short-name>
# Needs sudo and gh with admin on the repo. Safe to rerun: it keeps an existing registration.
set -euo pipefail
REPO=$1 NAME=$2
RUNNER_USER=ci-runner
DIR=/home/$RUNNER_USER/$NAME
VER=$(gh api repos/actions/runner/releases/latest --jq .tag_name | sed 's/^v//')

id "$RUNNER_USER" >/dev/null 2>&1 || sudo useradd -m -s /bin/bash "$RUNNER_USER"
sudo usermod -aG docker "$RUNNER_USER"

if ! sudo test -x "$DIR/config.sh"; then
  sudo -u "$RUNNER_USER" mkdir -p "$DIR"
  sudo -u "$RUNNER_USER" bash -c "cd '$DIR' && curl -fsSL https://github.com/actions/runner/releases/download/v$VER/actions-runner-linux-x64-$VER.tar.gz | tar xz"
fi

# A public repo runs outside contributors' PR code only after approval.
if [ "$(gh api "repos/$REPO" --jq .private)" = false ]; then
  gh api -X PUT "repos/$REPO/actions/permissions/fork-pr-contributor-approval" -f approval_policy=all_external_contributors
fi

if ! sudo test -e "$DIR/.runner"; then
  TOKEN=$(gh api -X POST "repos/$REPO/actions/runners/registration-token" --jq .token)
  sudo -u "$RUNNER_USER" bash -c "cd '$DIR' && ./config.sh --unattended --replace --url 'https://github.com/$REPO' --token '$TOKEN' --name 'home-vps-$NAME' --labels home-vps --work _work"
fi
# A user systemd session, so jobs can run `systemctl --user` without root.
sudo loginctl enable-linger "$RUNNER_USER"
sudo grep -q '^XDG_RUNTIME_DIR=' "$DIR/.env" 2>/dev/null ||
  echo "XDG_RUNTIME_DIR=/run/user/$(id -u "$RUNNER_USER")" | sudo -u "$RUNNER_USER" tee -a "$DIR/.env" >/dev/null
sudo test -e "$DIR/.service" || sudo bash -c "cd '$DIR' && ./svc.sh install $RUNNER_USER"
sudo systemctl restart "$(sudo cat "$DIR/.service")"
gh api "repos/$REPO/actions/runners" --jq '.runners[] | "\(.name) \(.status)"'
