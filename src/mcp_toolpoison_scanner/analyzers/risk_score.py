from __future__ import annotations

from mcp_toolpoison_scanner.models import Finding, ScanSummary, ToolCapabilitySummary
from mcp_toolpoison_scanner.utils.severity import risk_level_from_score

BASE_SCORES = {
    "CRITICAL": 35,
    "HIGH": 20,
    "MEDIUM": 10,
    "LOW": 3,
    "INFO": 1,
}


def build_summary(
    findings: list[Finding],
    capability_summaries: list[ToolCapabilitySummary],
) -> ScanSummary:
    counts = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0,
        "INFO": 0,
    }
    score = 0

    by_tool_tags: dict[str, set[str]] = {}
    by_source_rules: dict[str, set[str]] = {}

    for finding in findings:
        severity = finding.severity.upper()
        counts[severity] = counts.get(severity, 0) + 1
        score += BASE_SCORES.get(severity, 0)
        if finding.tool_name:
            by_tool_tags.setdefault(finding.tool_name, set()).update(finding.tags)
        by_source_rules.setdefault(finding.file_path, set()).add(finding.rule_id)

    for tool_name, tags in by_tool_tags.items():
        if "exfiltration" in tags and "stealth" in tags:
            score += 15

    for summary in capability_summaries:
        capabilities = set(summary.capabilities)
        if {"credential_access", "network_request"} <= capabilities:
            score += 20
        if "command_exec" in capabilities:
            score += 15
        if {"file_read", "network_request"} <= capabilities:
            score += 10
        if {"command_exec", "network_request"} <= capabilities:
            score += 20
        if {"browser_control", "credential_access"} <= capabilities:
            score += 20

    for file_path, rule_ids in by_source_rules.items():
        if len(rule_ids) > 1 and file_path.lower().endswith("readme.md"):
            score += 10

    score = min(score, 100)
    return ScanSummary(
        critical_count=counts["CRITICAL"],
        high_count=counts["HIGH"],
        medium_count=counts["MEDIUM"],
        low_count=counts["LOW"],
        info_count=counts["INFO"],
        risk_score=score,
        risk_level=risk_level_from_score(score),
    )

