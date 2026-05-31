#!/usr/bin/env bash
# mise: Python / uv / ffmpeg  |  uv: audit + frozen sync from uv.lock
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# shellcheck source=lib/uv-policy.sh
source "$ROOT/scripts/lib/uv-policy.sh"

if ! command -v mise >/dev/null 2>&1; then
  echo "Error: mise is required. See https://mise.jdx.dev/" >&2
  exit 1
fi

if ! mise trust --show 2>/dev/null | grep -qF "$ROOT/.mise.toml"; then
  echo "==> mise trust (one-time for this project)"
  mise trust "$ROOT/.mise.toml" 2>/dev/null || mise trust
fi

if [[ ! -f uv.lock ]]; then
  echo "Error: uv.lock not found. Run ./scripts/lock-deps.sh first." >&2
  exit 1
fi

echo "==> mise install (python, uv, ffmpeg)"
mise install

# Stale venv from another Python (e.g. 3.12) breaks basic-pitch on macOS
if [[ -d .venv ]] && [[ -f .venv/pyvenv.cfg ]]; then
  venv_py="$(grep '^version' .venv/pyvenv.cfg | cut -d= -f2 | tr -d ' ')"
  want_py="$(mise exec -- python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
  if [[ "$venv_py" != "$want_py"* ]]; then
    echo "==> Removing .venv (was Python $venv_py, want $want_py)"
    rm -rf .venv
  fi
fi

echo "==> uv audit (fail only if severity >= ${AUDIT_FAIL_SEVERITY:-CRITICAL})"
uv_audit_locked

echo "==> uv sync --frozen (install exactly uv.lock into .venv)"
mise exec -- uv sync --all-groups --frozen

echo ""
echo "Done."
echo "  Update lockfile: ./scripts/lock-deps.sh"
echo "  ./scripts/run.sh --help"
