from __future__ import annotations

from pathlib import Path

from mcp_toolpoison_scanner.extractors.base import ExtractionBundle
from mcp_toolpoison_scanner.models import TextArtifact


def extract_from_markdown(path: Path) -> ExtractionBundle:
    text = path.read_text(encoding="utf-8")
    return ExtractionBundle(
        text_artifacts=[
            TextArtifact(
                field="readme",
                content=text,
                source_file=str(path),
                line_number=1,
                extracted_from="markdown",
                context=path.name,
            )
        ]
    )

