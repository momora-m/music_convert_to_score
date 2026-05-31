# Shared uv supply-chain helpers (source from other scripts).
# shellcheck shell=bash

# Days to wait before adopting newly uploaded PyPI releases (lock resolution only).
STABILITY_DAYS="${STABILITY_DAYS:-7}"

# Audit: exit 1 only for this severity or higher (UNKNOWN never fails).
AUDIT_FAIL_SEVERITY="${AUDIT_FAIL_SEVERITY:-CRITICAL}"

uv_exclude_newer_iso() {
  mise exec -- python -c "
from datetime import datetime, timedelta, timezone
days = int('${STABILITY_DAYS}')
cutoff = datetime.now(timezone.utc) - timedelta(days=days)
print(cutoff.strftime('%Y-%m-%dT%H:%M:%SZ'))
"
}

uv_audit_locked() {
  export AUDIT_FAIL_SEVERITY
  "$ROOT/scripts/audit-deps.sh"
}
