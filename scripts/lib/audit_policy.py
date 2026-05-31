"""Map uv audit findings to severity via OSV; fail only at configured threshold."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

OSV_API = "https://api.osv.dev/v1/vulns/"

# Ordered lowest → highest
SEVERITY_LEVELS = ("UNKNOWN", "LOW", "MEDIUM", "HIGH", "CRITICAL")

GITHUB_SEVERITY = {
    "CRITICAL": "CRITICAL",
    "HIGH": "HIGH",
    "MODERATE": "MEDIUM",
    "MEDIUM": "MEDIUM",
    "LOW": "LOW",
}


@dataclass(frozen=True)
class Finding:
    package: str
    version: str
    vuln_id: str
    summary: str
    severity: str

    @property
    def level_index(self) -> int:
        return SEVERITY_LEVELS.index(self.severity)


def _level_index(severity: str) -> int:
    return SEVERITY_LEVELS.index(severity)


def normalize_github_severity(value: str) -> str:
    return GITHUB_SEVERITY.get(value.upper(), "UNKNOWN")


def cvss31_base_score(vector: str) -> float | None:
    """Compute CVSS v3.0/v3.1 base score from a vector string."""
    if not vector.startswith("CVSS:3."):
        return None
    parts = vector.split("/")[1:]
    metrics: dict[str, str] = {}
    for part in parts:
        if ":" not in part:
            continue
        key, val = part.split(":", 1)
        metrics[key] = val

    required = ("AV", "AC", "PR", "UI", "S", "C", "I", "A")
    if not all(k in metrics for k in required):
        return None

    av = {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2}[metrics["AV"]]
    ac = {"L": 0.77, "H": 0.44}[metrics["AC"]]
    pr_map = {
        "N": {True: 0.85, False: 0.85},
        "L": {True: 0.77, False: 0.62},
        "H": {True: 0.65, False: 0.27},
    }
    scope_changed = metrics["S"] == "C"
    pr = pr_map[metrics["PR"]][scope_changed]
    ui = {"N": 0.85, "R": 0.62}[metrics["UI"]]
    c = {"H": 0.56, "L": 0.22, "N": 0.0}[metrics["C"]]
    i = {"H": 0.56, "L": 0.22, "N": 0.0}[metrics["I"]]
    a = {"H": 0.56, "L": 0.22, "N": 0.0}[metrics["A"]]

    exploitability = 8.22 * av * ac * pr * ui
    impact_sub = 1 - (1 - c) * (1 - i) * (1 - a)
    if scope_changed:
        impact = 7.52 * (impact_sub - 0.029) - 3.25 * (impact_sub - 0.02) ** 15
    else:
        impact = 6.42 * (impact_sub - 0.029) - 3.25 * (impact_sub - 0.02) ** 15

    if impact <= 0:
        return 0.0
    score = min(exploitability + impact, 10.0)
    if scope_changed:
        score = min(1.08 * (exploitability + impact), 10.0)
    return round(score, 1)


def score_to_severity(score: float) -> str:
    if score >= 9.0:
        return "CRITICAL"
    if score >= 7.0:
        return "HIGH"
    if score >= 4.0:
        return "MEDIUM"
    return "LOW"


def fetch_osv(vuln_id: str) -> dict[str, Any] | None:
    url = f"{OSV_API}{vuln_id}"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.load(response)
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
        return None


def severity_from_osv(osv: dict[str, Any]) -> str:
    database = osv.get("database_specific") or {}
    github = database.get("severity")
    if isinstance(github, str):
        normalized = normalize_github_severity(github)
        if normalized != "UNKNOWN":
            return normalized

    best_score = -1.0
    for entry in osv.get("severity") or []:
        vector = entry.get("score") or ""
        score = cvss31_base_score(vector)
        if score is not None and score > best_score:
            best_score = score

    if best_score < 0:
        return "UNKNOWN"
    return score_to_severity(best_score)


def classify_finding(vuln_id: str, osv_cache: dict[str, dict[str, Any]]) -> str:
    if vuln_id not in osv_cache:
        osv_cache[vuln_id] = fetch_osv(vuln_id) or {}
    osv = osv_cache[vuln_id]
    if not osv:
        return "UNKNOWN"
    return severity_from_osv(osv)


def run_uv_audit_json() -> dict[str, Any]:
    proc = subprocess.run(
        ["uv", "audit", "--locked", "--output-format", "json"],
        check=False,
        capture_output=True,
        text=True,
    )
    if not proc.stdout.strip():
        print(proc.stderr, file=sys.stderr)
        sys.exit(proc.returncode if proc.returncode != 0 else 2)
    return json.loads(proc.stdout)


def audit_fail_threshold() -> str:
    return os.environ.get("AUDIT_FAIL_SEVERITY", "CRITICAL").upper()


def main() -> int:
    threshold = audit_fail_threshold()
    if threshold not in SEVERITY_LEVELS:
        print(f"Invalid AUDIT_FAIL_SEVERITY: {threshold}", file=sys.stderr)
        return 2

    data = run_uv_audit_json()
    vulns = data.get("vulnerabilities") or []
    if not vulns:
        print("uv audit: no vulnerabilities")
        return 0

    osv_cache: dict[str, dict[str, Any]] = {}
    findings: list[Finding] = []
    for item in vulns:
        dep = item.get("dependency") or {}
        vuln_id = item.get("id") or item.get("display_id") or "UNKNOWN"
        severity = classify_finding(vuln_id, osv_cache)
        findings.append(
            Finding(
                package=dep.get("name", "?"),
                version=dep.get("version", "?"),
                vuln_id=vuln_id,
                summary=item.get("summary") or "",
                severity=severity,
            )
        )

    min_fail = _level_index(threshold)
    critical_or_worse = [f for f in findings if f.level_index >= min_fail]

    print(f"uv audit: {len(findings)} vulnerability(ies) (fail if severity >= {threshold})")
    for f in sorted(findings, key=lambda x: (-x.level_index, x.package, x.vuln_id)):
        marker = "FAIL" if f.level_index >= min_fail else "warn"
        print(f"  [{marker}] {f.severity:8} {f.package}=={f.version} {f.vuln_id}: {f.summary}")

    if critical_or_worse:
        print(
            f"\nBlocked: {len(critical_or_worse)} finding(s) at {threshold} or above.",
            file=sys.stderr,
        )
        return 1

    print(f"\nOK: no findings at {threshold} or above ({len(findings)} below threshold).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
