from pathlib import Path

from mcp_toolpoison_scanner.scanner import Scanner


def test_vulnerable_sample_detects_critical_finding() -> None:
    result = Scanner().scan(Path("samples/vulnerable_mcp_server"))
    severities = {finding.severity.upper() for finding in result.findings}

    assert "CRITICAL" in severities
