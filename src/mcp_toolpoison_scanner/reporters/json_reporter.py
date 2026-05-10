from __future__ import annotations

import json
from pathlib import Path

from mcp_toolpoison_scanner.models import ScanResult


def write_json_report(result: ScanResult, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result.model_dump(mode="json"), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return output_path

