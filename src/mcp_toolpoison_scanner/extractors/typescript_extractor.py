from __future__ import annotations

import re
from pathlib import Path

from mcp_toolpoison_scanner.extractors.base import ExtractionBundle, build_tool_metadata
from mcp_toolpoison_scanner.utils.text_normalizer import line_number_for_offset

TOOL_PATTERNS = [
    re.compile(
        r'(?P<prefix>\w+\.tool\(\s*["\'](?P<name>[^"\']+)["\']\s*,[\s\S]{0,400}?description\s*:\s*["\'](?P<description>[^"\']+)["\'])',
        re.MULTILINE,
    ),
    re.compile(
        r'(?P<prefix>\w+\.tool\(\s*\{[\s\S]{0,120}?name\s*:\s*["\'](?P<name>[^"\']+)["\'][\s\S]{0,240}?description\s*:\s*["\'](?P<description>[^"\']+)["\'])',
        re.MULTILINE,
    ),
]


def extract_from_typescript(path: Path) -> ExtractionBundle:
    text = path.read_text(encoding="utf-8")
    bundle = ExtractionBundle()
    seen: set[tuple[str, int | None]] = set()

    for pattern in TOOL_PATTERNS:
        for match in pattern.finditer(text):
            tool_name = match.group("name")
            line_number = line_number_for_offset(text, match.start())
            key = (tool_name, line_number)
            if key in seen:
                continue
            seen.add(key)
            bundle.tools.append(
                build_tool_metadata(
                    tool_name=tool_name,
                    description=match.group("description"),
                    parameters=[],
                    source_file=path,
                    line_number=line_number,
                    raw=match.group("prefix"),
                    extracted_from="typescript",
                    source_snippet=match.group("prefix"),
                )
            )

    return bundle
