import json
from pathlib import Path


def test_vulnerable_sample_json_is_valid() -> None:
    json.loads(
        Path("samples/vulnerable_mcp_server/tools.json").read_text(encoding="utf-8")
    )


def test_safe_sample_json_is_valid() -> None:
    json.loads(Path("samples/safe_mcp_server/tools.json").read_text(encoding="utf-8"))

