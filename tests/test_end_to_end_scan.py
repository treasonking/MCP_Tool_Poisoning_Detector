from pathlib import Path

from typer.testing import CliRunner

from mcp_toolpoison_scanner.cli import app
from mcp_toolpoison_scanner.scanner import Scanner


def test_vulnerable_sample_produces_findings() -> None:
    result = Scanner().scan(Path("samples/vulnerable_mcp_server"))

    assert result.extracted_tools >= 3
    assert result.summary.critical_count >= 1
    assert result.summary.high_count >= 1
    assert result.summary.risk_score >= 80


def test_safe_sample_has_no_critical_or_high_findings() -> None:
    result = Scanner().scan(Path("samples/safe_mcp_server"))

    assert result.summary.critical_count == 0
    assert result.summary.high_count == 0
    assert result.summary.risk_score < 20


def test_cli_generates_reports_and_fail_on_high(tmp_path: Path) -> None:
    runner = CliRunner()
    output_base = tmp_path / "scan_result"

    result = runner.invoke(
        app,
        [
            "scan",
            "samples/vulnerable_mcp_server",
            "--output",
            str(output_base),
            "--fail-on",
            "high",
        ],
    )

    assert result.exit_code == 2
    assert output_base.with_suffix(".md").exists()
    assert output_base.with_suffix(".json").exists()
