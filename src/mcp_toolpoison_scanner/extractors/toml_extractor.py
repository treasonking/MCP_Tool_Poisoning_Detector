from __future__ import annotations

from pathlib import Path

try:
    import tomllib
except ImportError:  # pragma: no cover
    import tomli as tomllib

from mcp_toolpoison_scanner.extractors.base import (
    ExtractionBundle,
    build_parameter_list,
    build_tool_metadata,
    iter_tool_like_dicts,
)
from mcp_toolpoison_scanner.models import TextArtifact
from mcp_toolpoison_scanner.utils.text_normalizer import line_number_for_substring


def extract_from_toml(path: Path) -> ExtractionBundle:
    text = path.read_text(encoding="utf-8")
    data = tomllib.loads(text)
    bundle = ExtractionBundle()

    for candidate in iter_tool_like_dicts(data):
        schema = candidate.get("inputSchema") or candidate.get("parameters")
        tool_name = str(candidate["name"])
        bundle.tools.append(
            build_tool_metadata(
                tool_name=tool_name,
                description=candidate.get("description"),
                parameters=build_parameter_list(schema, text, path),
                source_file=path,
                line_number=line_number_for_substring(text, tool_name),
                raw=candidate,
                extracted_from="config",
            )
        )

    bundle.text_artifacts.append(
        TextArtifact(
            field="config",
            content=text,
            source_file=str(path),
            line_number=1,
            extracted_from="config",
            context=path.name,
        )
    )
    return bundle

