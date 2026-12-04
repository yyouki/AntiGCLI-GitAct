#!/usr/bin/env bash
set -Eeuo pipefail

if ! command -v agy >/dev/null 2>&1; then
  printf '%s\n' "ERROR: 'agy' was not found in PATH." >&2
  printf '%s\n' "Run scripts/install-antigravity.sh first, or reopen the Debian shell." >&2
  exit 127
fi

cat <<'EOF'
Starting the official Antigravity CLI in interactive Remote Control mode.

- The agent works in the current directory.
- Sign in with the same Google Account in the CLI and browser.
- Keep this Termux/Debian session running while using Remote Control.
- Exit the CLI to close this Remote Control session.

EOF

# Keep the caller's working directory so the agent opens the intended project.
exec agy --remote-control "$@"
