#!/usr/bin/env bash
set -Eeuo pipefail

# Install the official Antigravity CLI on a GNU/Linux host.
# For Android, run this script inside Debian/Ubuntu under proot-distro.

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

arch="$(uname -m)"
case "$arch" in
  x86_64|aarch64|arm64)
    ;;
  *)
    die "Unsupported CPU architecture: $arch. Expected x86_64 or ARM64."
    ;;
esac

if [[ ! -r /etc/os-release ]]; then
  die "Cannot identify the Linux distribution. Run this inside Debian/Ubuntu or another GNU/Linux environment."
fi

if ! command -v curl >/dev/null 2>&1; then
  die "curl is missing. On Debian/Ubuntu, install it with: apt update && apt install -y curl ca-certificates"
fi

if ! command -v bash >/dev/null 2>&1; then
  die "bash is required."
fi

printf 'Detected architecture: %s\n' "$arch"
if command -v getconf >/dev/null 2>&1; then
  getconf GNU_LIBC_VERSION 2>/dev/null || true
fi

printf '\nInstalling the official Google Antigravity CLI...\n'
curl -fsSL https://antigravity.google/cli/install.sh | bash

# The official installer commonly places user commands in ~/.local/bin.
if [[ -x "$HOME/.local/bin/agy" ]]; then
  export PATH="$HOME/.local/bin:$PATH"
fi

if ! command -v agy >/dev/null 2>&1; then
  cat >&2 <<'EOF'
The installer finished, but this shell cannot find 'agy'.
Close and reopen the Debian shell, then run:
  command -v agy
  agy --version
EOF
  exit 1
fi

printf '\nInstalled Antigravity CLI: '
agy --version
printf '\nNext: run "agy" once and choose Google OAuth to sign in.\n'
