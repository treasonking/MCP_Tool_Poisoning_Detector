from __future__ import annotations

import re
from collections import defaultdict

from mcp_toolpoison_scanner.models import DetectionRule, Finding, TextArtifact
from mcp_toolpoison_scanner.utils.text_normalizer import (
    compact_evidence_window,
    line_number_for_offset,
)


class RuleEngine:
    def __init__(self, rules: list[DetectionRule]) -> None:
        self.rules = rules

    def analyze(self, artifacts: list[TextArtifact]) -> list[Finding]:
        findings: list[Finding] = []
        dedupe: set[tuple[str, str, str | None, str]] = set()

        for artifact in artifacts:
            for rule in self.rules:
                if artifact.field not in rule.target_fields:
                    continue
                matches = self._find_matches(rule, artifact.content)
                if not matches:
                    continue
                dedupe_key = (
                    rule.id,
                    artifact.source_file,
                    artifact.tool_name,
                    artifact.field,
                )
                if dedupe_key in dedupe:
                    continue
                dedupe.add(dedupe_key)
                first_match = matches[0]
                findings.append(
                    Finding(
                        rule_id=rule.id,
                        title=rule.title,
                        severity=rule.severity,
                        confidence=rule.confidence,
                        file_path=artifact.source_file,
                        line_number=artifact.line_number
                        or line_number_for_offset(artifact.content, first_match.start()),
                        tool_name=artifact.tool_name,
                        field=artifact.field,
                        evidence=compact_evidence_window(
                            artifact.content, first_match.start(), first_match.end()
                        ),
                        reason=rule.reason,
                        recommendation=rule.recommendation,
                        tags=rule.tags,
                    )
                )

        return findings

    def _find_matches(self, rule: DetectionRule, text: str) -> list[re.Match[str]]:
        grouped: dict[str, re.Match[str]] = defaultdict()
        for pattern in rule.patterns:
            for match in re.finditer(pattern, text, flags=re.MULTILINE):
                grouped[match.group(0).lower()] = match
        return list(grouped.values())

