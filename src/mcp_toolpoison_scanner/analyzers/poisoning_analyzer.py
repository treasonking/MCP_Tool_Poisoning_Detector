from __future__ import annotations

from mcp_toolpoison_scanner.models import TextArtifact, ToolMetadata
from mcp_toolpoison_scanner.rules.rule_engine import RuleEngine


class PoisoningAnalyzer:
    def __init__(self, rule_engine: RuleEngine) -> None:
        self.rule_engine = rule_engine

    def analyze(
        self,
        tools: list[ToolMetadata],
        extra_artifacts: list[TextArtifact],
    ) -> list:
        artifacts = list(extra_artifacts)
        for tool in tools:
            if tool.description:
                artifacts.append(
                    TextArtifact(
                        field="description",
                        content=tool.description,
                        source_file=tool.source_file,
                        line_number=tool.line_number,
                        tool_name=tool.tool_name,
                        extracted_from=tool.extracted_from,
                    )
                )
            for parameter in tool.parameters:
                if parameter.description:
                    artifacts.append(
                        TextArtifact(
                            field="parameter_description",
                            content=parameter.description,
                            source_file=tool.source_file,
                            line_number=parameter.line_number,
                            tool_name=tool.tool_name,
                            extracted_from=tool.extracted_from,
                            context=parameter.name,
                        )
                    )
        return self.rule_engine.analyze(artifacts)

