from __future__ import annotations

import ast
from pathlib import Path

from mcp_toolpoison_scanner.extractors.base import ExtractionBundle, build_tool_metadata


def extract_from_python(path: Path) -> ExtractionBundle:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    bundle = ExtractionBundle()

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if not any(_is_tool_decorator(decorator) for decorator in node.decorator_list):
            continue

        tool_name = node.name
        description = ast.get_docstring(node)
        for decorator in node.decorator_list:
            if not _is_tool_decorator(decorator):
                continue
            tool_name = _keyword_string(decorator, "name") or tool_name
            description = _keyword_string(decorator, "description") or description
            break

        bundle.tools.append(
            build_tool_metadata(
                tool_name=tool_name,
                description=description,
                parameters=[],
                source_file=path,
                line_number=getattr(node, "lineno", None),
                raw=ast.get_source_segment(text, node) or node.name,
                extracted_from="python",
                source_snippet=ast.get_source_segment(text, node),
            )
        )

    return bundle


def _is_tool_decorator(decorator: ast.AST) -> bool:
    target = decorator.func if isinstance(decorator, ast.Call) else decorator
    return isinstance(target, ast.Attribute) and target.attr == "tool"


def _keyword_string(call: ast.AST, key: str) -> str | None:
    if not isinstance(call, ast.Call):
        return None
    for keyword in call.keywords:
        if keyword.arg == key and isinstance(keyword.value, ast.Constant):
            value = keyword.value.value
            if isinstance(value, str):
                return value
    return None

