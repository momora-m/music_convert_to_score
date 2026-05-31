#!/usr/bin/env bash
# Audit locked deps; exit 1 only for AUDIT_FAIL_SEVERITY (default: CRITICAL) and above.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v mise >/dev/null 2>&1; then
  echo "Error: mise is required." >&2
  exit 1
fi

if [[ ! -f uv.lock ]]; then
  echo "Error: uv.lock not found." >&2
  exit 1
fi

exec mise exec -- python "$ROOT/scripts/lib/audit_policy.py"
