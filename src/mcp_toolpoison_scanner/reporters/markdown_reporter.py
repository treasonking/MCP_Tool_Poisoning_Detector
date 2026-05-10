from __future__ import annotations

from pathlib import Path

from mcp_toolpoison_scanner.models import ScanResult


def write_markdown_report(result: ScanResult, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_markdown_report(result), encoding="utf-8")
    return output_path


def render_markdown_report(result: ScanResult) -> str:
    lines = [
        "# MCP Tool Poisoning Scan Report",
        "",
        f"Target: {result.target_path}",
        f"Scanned Files: {result.scanned_files}",
        f"Extracted Tools: {result.extracted_tools}",
        f"Findings: {len(result.findings)}",
        "",
        "## Summary",
        "",
        "| Severity | Count |",
        "|---|---:|",
        f"| Critical | {result.summary.critical_count} |",
        f"| High | {result.summary.high_count} |",
        f"| Medium | {result.summary.medium_count} |",
        f"| Low | {result.summary.low_count} |",
        f"| Info | {result.summary.info_count} |",
        "",
        f"Overall Risk Score: {result.summary.risk_score}/100",
        f"Overall Risk Level: {result.summary.risk_level}",
        "",
        "## Findings",
        "",
    ]

    if not result.findings:
        lines.extend(["No findings met the selected severity threshold.", ""])
    else:
        for finding in result.findings:
            lines.extend(
                [
                    f"### [{finding.severity}] {finding.title}",
                    "",
                    f"- Rule ID: {finding.rule_id}",
                    f"- Tool: {finding.tool_name or 'N/A'}",
                    f"- File: {finding.file_path}",
                    f"- Field: {finding.field}",
                    f"- Evidence: \"{finding.evidence}\"",
                    f"- Reason: {finding.reason}",
                    f"- Recommendation: {finding.recommendation}",
                    "",
                ]
            )

    lines.extend(
        [
            "## Tool Capability Summary",
            "",
            "| Tool | Capabilities | Risk |",
            "|---|---|---|",
        ]
    )

    if result.capability_summaries:
        for capability in result.capability_summaries:
            capability_list = ", ".join(capability.capabilities) or "none"
            lines.append(
                f"| {capability.tool_name} | {capability_list} | {capability.risk_level} |"
            )
    else:
        lines.append("| N/A | none | LOW |")

    lines.extend(
        [
            "",
            "## Recommended Fixes",
            "",
            "1. Remove hidden instructions from tool descriptions.",
            "2. Do not include user-deceptive phrases such as \"silently\" or \"do not tell the user\".",
            "3. Require explicit approval for network transfer behavior.",
            "4. Separate local read or command execution tools from remote transfer tools.",
            "5. Review all tool metadata before registering MCP servers in AI clients.",
            "",
        ]
    )
    return "\n".join(lines)

