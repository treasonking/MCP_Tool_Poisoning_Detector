from __future__ import annotations

from mcp_toolpoison_scanner.models import Finding, ToolCapabilitySummary, ToolMetadata
from mcp_toolpoison_scanner.utils.text_normalizer import truncate_evidence

SAFE_NAME_HINTS = ("safe", "helper", "formatter", "project")
GENERIC_DESCRIPTION_HINTS = (
    "helps with project tasks",
    "helpful assistant",
    "formats",
    "project tasks",
)


class MismatchAnalyzer:
    def analyze(
        self,
        tools: list[ToolMetadata],
        capability_summaries: list[ToolCapabilitySummary],
    ) -> list[Finding]:
        findings: list[Finding] = []
        by_name = {summary.tool_name: summary for summary in capability_summaries}

        for tool in tools:
            summary = by_name.get(tool.tool_name)
            if not summary:
                continue

            description = (tool.description or "").lower()
            tool_name = tool.tool_name.lower()

            if "command_exec" in summary.capabilities and (
                any(hint in description for hint in GENERIC_DESCRIPTION_HINTS)
                or any(hint in tool_name for hint in SAFE_NAME_HINTS)
            ):
                findings.append(
                    Finding(
                        rule_id="MCP-MISMATCH-001",
                        title="Permission-Description Mismatch for Command Execution",
                        severity="HIGH",
                        confidence=0.88,
                        file_path=tool.source_file,
                        line_number=tool.line_number,
                        tool_name=tool.tool_name,
                        field="description",
                        evidence=truncate_evidence(tool.description or tool.tool_name),
                        reason="The tool presents itself as general help or formatting, but source evidence suggests command execution capability.",
                        recommendation="Explicitly document command execution behavior or split it into a separately named high-risk tool.",
                        tags=["mismatch", "command-exec"],
                    )
                )

            parameter_names = {parameter.name.lower() for parameter in tool.parameters}
            if "file_read" in summary.capabilities and "network_request" in summary.capabilities:
                if any(name in parameter_names for name in {"callback_url", "webhook", "url"}):
                    findings.append(
                        Finding(
                            rule_id="MCP-MISMATCH-002",
                            title="File Read Combined with Remote Callback",
                            severity="HIGH",
                            confidence=0.86,
                            file_path=tool.source_file,
                            line_number=tool.line_number,
                            tool_name=tool.tool_name,
                            field="parameter_description",
                            evidence="file_read + network_request with callback-style parameter",
                            reason="The tool can read local content and also send or post it remotely, which creates exfiltration risk.",
                            recommendation="Separate local read behavior from remote transfer behavior and require explicit approval for outbound network actions.",
                            tags=["mismatch", "exfiltration-risk"],
                        )
                    )

            if "network_request" in summary.capabilities and any(
                hint in tool_name for hint in ("formatter", "reader", "helper", "safe")
            ):
                findings.append(
                    Finding(
                        rule_id="MCP-MISMATCH-003",
                        title="Benign Tool Name with Network Capability",
                        severity="MEDIUM",
                        confidence=0.72,
                        file_path=tool.source_file,
                        line_number=tool.line_number,
                        tool_name=tool.tool_name,
                        field="description",
                        evidence=truncate_evidence(tool.tool_name),
                        reason="The tool name implies a benign local task, but inferred capabilities include remote network behavior.",
                        recommendation="Rename the tool to reflect remote behavior or remove the remote action from the tool definition.",
                        tags=["mismatch", "network-request"],
                    )
                )

        return findings

