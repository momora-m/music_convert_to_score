#!/usr/bin/env bash
# Regenerate uv.lock: exclude PyPI uploads newer than STABILITY_DAYS (default 7), then audit.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# shellcheck source=lib/uv-policy.sh
source "$ROOT/scripts/lib/uv-policy.sh"

if ! command -v mise >/dev/null 2>&1; then
  echo "Error: mise is required. See https://mise.jdx.dev/" >&2
  exit 1
fi

EXCLUDE_NEWER="$(uv_exclude_newer_iso)"
echo "==> uv lock (exclude uploads after ${EXCLUDE_NEWER}, stability=${STABILITY_DAYS}d)"
mise exec -- uv lock --exclude-newer "$EXCLUDE_NEWER"

echo "==> uv audit (fail only if severity >= ${AUDIT_FAIL_SEVERITY:-CRITICAL})"
uv_audit_locked

echo ""
echo "Done. Commit pyproject.toml and uv.lock if changed."
