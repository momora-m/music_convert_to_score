#!/usr/bin/env bash
# Run CLI via mise + uv (project .venv only).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v mise >/dev/null 2>&1; then
  echo "Error: mise is required. Run ./scripts/setup.sh first." >&2
  exit 1
fi

if [[ ! -d "$ROOT/.venv" ]]; then
  echo "Missing .venv. Run: ./scripts/setup.sh" >&2
  exit 1
fi

exec mise exec -- uv run music-convert-to-score "$@"
