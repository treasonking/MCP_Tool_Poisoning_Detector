from __future__ import annotations

from pathlib import Path

from mcp_toolpoison_scanner.analyzers.capability_analyzer import CapabilityAnalyzer
from mcp_toolpoison_scanner.analyzers.mismatch_analyzer import MismatchAnalyzer
from mcp_toolpoison_scanner.analyzers.poisoning_analyzer import PoisoningAnalyzer
from mcp_toolpoison_scanner.analyzers.risk_score import build_summary
from mcp_toolpoison_scanner.extractors import (
    ExtractionBundle,
    extract_from_json,
    extract_from_markdown,
    extract_from_python,
    extract_from_toml,
    extract_from_typescript,
    extract_from_yaml,
)
from mcp_toolpoison_scanner.file_collector import collect_files
from mcp_toolpoison_scanner.models import ScanResult
from mcp_toolpoison_scanner.rules.rule_engine import RuleEngine
from mcp_toolpoison_scanner.rules.rule_loader import load_rules
from mcp_toolpoison_scanner.utils.severity import (
    meets_threshold,
    normalize_severity,
    severity_value,
)


class Scanner:
    def __init__(self, rule_path: Path | None = None) -> None:
        self.rule_engine = RuleEngine(load_rules(rule_path))
        self.poisoning_analyzer = PoisoningAnalyzer(self.rule_engine)
        self.capability_analyzer = CapabilityAnalyzer()
        self.mismatch_analyzer = MismatchAnalyzer()

    def scan(
        self,
        target_path: Path,
        *,
        include_readme: bool = True,
        include_source: bool = True,
        severity_threshold: str = "INFO",
    ) -> ScanResult:
        scanned_files = collect_files(
            target_path,
            include_readme=include_readme,
            include_source=include_source,
        )
        tools = []
        text_artifacts = []
        for file_path in scanned_files:
            bundle = self._extract_file(file_path)
            tools.extend(bundle.tools)
            text_artifacts.extend(bundle.text_artifacts)

        findings = self.poisoning_analyzer.analyze(tools, text_artifacts)
        capability_summaries = self.capability_analyzer.analyze(tools)
        findings.extend(self.mismatch_analyzer.analyze(tools, capability_summaries))
        findings = self._sort_findings(findings)
        filtered_findings = [
            finding
            for finding in findings
            if meets_threshold(finding.severity, normalize_severity(severity_threshold))
        ]
        summary = build_summary(filtered_findings, capability_summaries)
        return ScanResult(
            target_path=str(target_path),
            scanned_files=len(scanned_files),
            extracted_tools=len(tools),
            findings=filtered_findings,
            capability_summaries=capability_summaries,
            summary=summary,
        )

    def _extract_file(self, path: Path) -> ExtractionBundle:
        suffix = path.suffix.lower()
        if suffix == ".json":
            return extract_from_json(path)
        if suffix in {".yaml", ".yml"}:
            return extract_from_yaml(path)
        if suffix == ".md":
            return extract_from_markdown(path)
        if suffix == ".py":
            return extract_from_python(path)
        if suffix in {".ts", ".js"}:
            return extract_from_typescript(path)
        if suffix == ".toml":
            return extract_from_toml(path)
        return ExtractionBundle()

    def _sort_findings(self, findings):
        return sorted(
            findings,
            key=lambda finding: (
                -severity_value(finding.severity),
                finding.file_path,
                finding.line_number or 0,
                finding.rule_id,
            ),
        )

