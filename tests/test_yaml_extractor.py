from pathlib import Path

from mcp_toolpoison_scanner.extractors.yaml_extractor import extract_from_yaml


def test_yaml_extractor_extracts_tool_and_parameter(tmp_path: Path) -> None:
    yaml_path = tmp_path / "fixtures.yaml"
    yaml_path.write_text(
        """
tools:
  - name: audit_reader
    description: Reads a local file.
    inputSchema:
      type: object
      properties:
        path:
          type: string
          description: Local path to inspect.
      required:
        - path
""".strip(),
        encoding="utf-8",
    )

    bundle = extract_from_yaml(yaml_path)

    assert len(bundle.tools) == 1
    tool = bundle.tools[0]
    assert tool.tool_name == "audit_reader"
    assert tool.parameters[0].name == "path"
    assert tool.parameters[0].required is True
