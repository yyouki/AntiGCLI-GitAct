#!/usr/bin/env bash
set -Eeuo pipefail

printf '%s\n' "=== Antigravity host check ==="
printf 'OS: '
if [[ -r /etc/os-release ]]; then
  . /etc/os-release
  printf '%s\n' "${PRETTY_NAME:-unknown}"
else
  printf '%s\n' "unknown"
fi

printf 'Kernel architecture: %s\n' "$(uname -m)"

if command -v getconf >/dev/null 2>&1; then
  printf 'C library: '
  getconf GNU_LIBC_VERSION 2>/dev/null || printf '%s\n' "not detected"
else
  printf '%s\n' "C library: getconf unavailable"
fi

if command -v agy >/dev/null 2>&1; then
  printf 'Antigravity CLI: '
  agy --version
else
  printf '%s\n' "Antigravity CLI: not installed or not in PATH"
  exit 1
fi

printf '\n%s\n' "Environment check completed. This does not prove Android/PRoot OAuth compatibility."
