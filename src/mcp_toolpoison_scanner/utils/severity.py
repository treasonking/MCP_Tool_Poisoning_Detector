from __future__ import annotations

SEVERITY_ORDER = {
    "INFO": 0,
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 4,
}


def normalize_severity(severity: str) -> str:
    return severity.strip().upper()


def severity_value(severity: str) -> int:
    return SEVERITY_ORDER.get(normalize_severity(severity), 0)


def meets_threshold(severity: str, threshold: str) -> bool:
    return severity_value(severity) >= severity_value(threshold)


def highest_severity(severities: list[str]) -> str:
    if not severities:
        return "INFO"
    return max((normalize_severity(value) for value in severities), key=severity_value)


def risk_level_from_score(score: int) -> str:
    if score >= 80:
        return "CRITICAL"
    if score >= 50:
        return "HIGH"
    if score >= 20:
        return "MEDIUM"
    return "LOW"


def sort_key_for_severity(severity: str) -> tuple[int, str]:
    normalized = normalize_severity(severity)
    return (-severity_value(normalized), normalized)
