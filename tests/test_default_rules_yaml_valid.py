from mcp_toolpoison_scanner.rules.rule_loader import load_rules


def test_default_rules_load() -> None:
    rules = load_rules()
    assert len(rules) >= 7
    assert {rule.id for rule in rules} >= {
        "MCP-TP-001",
        "MCP-TP-002",
        "MCP-TP-003",
    }
