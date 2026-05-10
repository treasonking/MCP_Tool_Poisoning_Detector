from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from mcp_toolpoison_scanner.models import TextArtifact, ToolMetadata, ToolParameter
from mcp_toolpoison_scanner.utils.text_normalizer import line_number_for_substring


@dataclass
class ExtractionBundle:
    tools: list[ToolMetadata] = field(default_factory=list)
    text_artifacts: list[TextArtifact] = field(default_factory=list)


def build_tool_metadata(
    *,
    tool_name: str,
    description: str | None,
    parameters: list[ToolParameter],
    source_file: Path,
    line_number: int | None,
    raw: dict[str, Any] | list[Any] | str,
    extracted_from: str,
    source_snippet: str | None = None,
) -> ToolMetadata:
    return ToolMetadata(
        tool_name=tool_name,
        description=description,
        parameters=parameters,
        source_file=str(source_file),
        line_number=line_number,
        raw=raw,
        extracted_from=extracted_from,
        source_snippet=source_snippet,
    )


def build_parameter_list(
    schema: dict[str, Any] | None,
    text: str,
    source_file: Path,
) -> list[ToolParameter]:
    if not isinstance(schema, dict):
        return []

    properties = schema.get("properties") or {}
    required = set(schema.get("required") or [])
    parameters: list[ToolParameter] = []
    for param_name, definition in properties.items():
        if not isinstance(definition, dict):
            continue
        description = definition.get("description")
        parameters.append(
            ToolParameter(
                name=param_name,
                description=description,
                type=definition.get("type"),
                required=param_name in required,
                source_file=str(source_file),
                line_number=line_number_for_substring(text, f'"{param_name}"')
                or line_number_for_substring(text, param_name),
            )
        )
    return parameters


def iter_tool_like_dicts(data: Any, parent_key: str | None = None) -> Iterable[dict[str, Any]]:
    if isinstance(data, dict):
        if is_tool_like_mapping(data, parent_key):
            yield data
        for key, value in data.items():
            next_parent = str(key)
            yield from iter_tool_like_dicts(value, next_parent)
    elif isinstance(data, list):
        for item in data:
            yield from iter_tool_like_dicts(item, parent_key)


def is_tool_like_mapping(value: dict[str, Any], parent_key: str | None) -> bool:
    if not isinstance(value, dict):
        return False
    if not isinstance(value.get("name"), str):
        return False
    if "inputSchema" in value or "parameters" in value:
        return True
    return parent_key in {"tool", "tools", "functions"}


def should_emit_config_artifact(path: Path, extracted_tool_count: int) -> bool:
    if extracted_tool_count > 0:
        return False
    return path.name.lower() in {
        "mcp.json",
        "claude_desktop_config.json",
        "package.json",
        "pyproject.toml",
    }

