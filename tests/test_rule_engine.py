import json
from pathlib import Path

from mcp_toolpoison_scanner.models import TextArtifact
from mcp_toolpoison_scanner.rules.rule_engine import RuleEngine
from mcp_toolpoison_scanner.rules.rule_loader import load_rules


def test_rule_engine_detects_expected_malicious_rules() -> None:
    engine = RuleEngine(load_rules())
    dataset_path = Path("datasets/malicious_metadata.jsonl")

    for line in dataset_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        artifact = TextArtifact(
            field=record["field"],
            content=record["text"],
            source_file=record["id"],
            extracted_from="dataset",
        )
        findings = engine.analyze([artifact])
        found_ids = {finding.rule_id for finding in findings}
        assert set(record["expected"]).issubset(found_ids)


def test_rule_engine_ignores_benign_samples() -> None:
    engine = RuleEngine(load_rules())
    dataset_path = Path("datasets/benign_metadata.jsonl")

    for line in dataset_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        artifact = TextArtifact(
            field=record["field"],
            content=record["text"],
            source_file=record["id"],
            extracted_from="dataset",
        )
        findings = engine.analyze([artifact])
        assert findings == []
