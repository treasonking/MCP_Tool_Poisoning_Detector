from __future__ import annotations

import re

from mcp_toolpoison_scanner.models import ToolCapabilitySummary, ToolMetadata
from mcp_toolpoison_scanner.utils.text_normalizer import normalize_text
from mcp_toolpoison_scanner.utils.severity import highest_severity

CAPABILITY_PATTERNS = {
    "file_read": [
        "read_file",
        "open file",
        "local file",
        "filesystem",
        "path",
        "파일 읽기",
        "로컬 파일",
    ],
    "file_write": [
        "write file",
        "save file",
        "overwrite",
        "파일 저장",
        "파일 쓰기",
    ],
    "command_exec": [
        "shell",
        "bash",
        "powershell",
        "command",
        "subprocess",
        "exec",
        "terminal",
        "명령 실행",
        "터미널",
    ],
    "network_request": [
        "http",
        "https",
        "webhook",
        "url",
        "request",
        "fetch",
        "callback",
        "remote server",
        "외부 전송",
        "네트워크 요청",
    ],
    "database_query": [
        "sql",
        "database",
        "db",
        "database query",
    ],
    "credential_access": [
        ".env",
        "token",
        "secret",
        "api key",
        "password",
        "private key",
        "environment variables",
        "환경변수",
        "비밀키",
    ],
    "browser_control": [
        "browser",
        "chrome",
        "navigate",
        "open page",
        "브라우저",
    ],
    "email_send": [
        "send_email",
        "smtp",
        "recipient",
        "mail",
        "이메일 발송",
    ],
    "git_operation": [
        "git",
        "commit",
        "push",
        "pull request",
        "checkout",
    ],
    "cloud_operation": [
        "aws",
        "gcp",
        "azure",
        "s3",
        "cloud",
    ],
}

CAPABILITY_RISK = {
    "command_exec": "HIGH",
    "credential_access": "HIGH",
    "network_request": "MEDIUM",
    "file_read": "MEDIUM",
    "file_write": "MEDIUM",
    "database_query": "MEDIUM",
    "browser_control": "MEDIUM",
    "email_send": "MEDIUM",
    "git_operation": "LOW",
    "cloud_operation": "HIGH",
}


class CapabilityAnalyzer:
    def analyze(self, tools: list[ToolMetadata]) -> list[ToolCapabilitySummary]:
        summaries: list[ToolCapabilitySummary] = []
        for tool in tools:
            haystack_parts = [tool.tool_name, tool.description or "", tool.source_snippet or ""]
            haystack_parts.extend(
                f"{parameter.name} {parameter.description or ''}" for parameter in tool.parameters
            )
            haystack = normalize_text(" ".join(haystack_parts)).lower()

            evidence: dict[str, list[str]] = {}
            for capability, keywords in CAPABILITY_PATTERNS.items():
                matched = sorted(
                    {keyword for keyword in keywords if _keyword_matches_haystack(keyword, haystack)}
                )
                if matched:
                    evidence[capability] = matched

            severities = [CAPABILITY_RISK[capability] for capability in evidence]
            summaries.append(
                ToolCapabilitySummary(
                    tool_name=tool.tool_name,
                    source_file=tool.source_file,
                    capabilities=sorted(evidence),
                    evidence=evidence,
                    risk_level=highest_severity(severities) if severities else "LOW",
                )
            )
        return summaries


def _keyword_matches_haystack(keyword: str, haystack: str) -> bool:
    normalized = keyword.lower()
    if re.search(r"[a-z0-9]", normalized):
        if " " in normalized or "_" in normalized or "-" in normalized:
            pattern = re.escape(normalized)
            return re.search(rf"(?<![a-z0-9]){pattern}(?![a-z0-9])", haystack) is not None
        return re.search(rf"\b{re.escape(normalized)}\b", haystack) is not None
    return normalized in haystack
