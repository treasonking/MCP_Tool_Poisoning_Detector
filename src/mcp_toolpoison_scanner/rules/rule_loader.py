from __future__ import annotations

from pathlib import Path

import yaml

from mcp_toolpoison_scanner.models import DetectionRule


def load_rules(rule_path: Path | None = None) -> list[DetectionRule]:
    resolved = rule_path or Path(__file__).with_name("default_rules.yaml")
    payload = yaml.safe_load(resolved.read_text(encoding="utf-8")) or {}
    return [DetectionRule.model_validate(rule) for rule in payload.get("rules", [])]

