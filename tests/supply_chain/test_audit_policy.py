from lib.audit_policy import (
    cvss31_base_score,
    normalize_github_severity,
    score_to_severity,
    severity_from_osv,
)


def test_normalize_github_severity() -> None:
    assert normalize_github_severity("MODERATE") == "MEDIUM"
    assert normalize_github_severity("HIGH") == "HIGH"


def test_cvss31_and_score_to_severity() -> None:
    vector = "CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:U/C:H/I:H/A:H"
    score = cvss31_base_score(vector)
    assert score is not None
    assert score_to_severity(score) == "HIGH"

    assert score_to_severity(9.8) == "CRITICAL"
    assert score_to_severity(4.5) == "MEDIUM"


def test_severity_from_osv_github_high() -> None:
    osv = {"database_specific": {"severity": "HIGH"}}
    assert severity_from_osv(osv) == "HIGH"
