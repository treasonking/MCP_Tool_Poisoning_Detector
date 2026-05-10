from pathlib import Path

from mcp_toolpoison_scanner.scanner import Scanner


def test_safe_sample_has_no_critical_or_high_findings() -> None:
    result = Scanner().scan(Path("samples/safe_mcp_server"))
    severities = {finding.severity.upper() for finding in result.findings}

    assert "CRITICAL" not in severities
    assert "HIGH" not in severities

