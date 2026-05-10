from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from mcp_toolpoison_scanner.reporters.json_reporter import write_json_report
from mcp_toolpoison_scanner.reporters.markdown_reporter import write_markdown_report
from mcp_toolpoison_scanner.scanner import Scanner
from mcp_toolpoison_scanner.utils.severity import normalize_severity

app = typer.Typer(help="Static scanner for MCP metadata poisoning risks.")
console = Console()


@app.callback()
def main() -> None:
    """MCP metadata scanner CLI."""


@app.command()
def scan(
    target: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True),
    format: str = typer.Option("markdown,json", "--format"),
    output: Path = typer.Option(Path("reports/scan_result"), "--output"),
    severity_threshold: str = typer.Option("info", "--severity-threshold"),
    include_readme: bool = typer.Option(True, "--include-readme/--no-include-readme"),
    include_source: bool = typer.Option(True, "--include-source/--no-include-source"),
    fail_on: str = typer.Option("high", "--fail-on"),
    no_fail: bool = typer.Option(False, "--no-fail"),
) -> None:
    try:
        scanner = Scanner()
        result = scanner.scan(
            target,
            include_readme=include_readme,
            include_source=include_source,
            severity_threshold=severity_threshold,
        )
    except Exception as exc:  # pragma: no cover
        console.print(f"[red]Scanner error:[/red] {exc}")
        raise typer.Exit(code=3) from exc

    for finding in result.findings:
        tool_label = finding.tool_name or Path(finding.file_path).name
        console.print(f"[{finding.severity}] {tool_label} - {finding.title}")

    report_formats = {item.strip().lower() for item in format.split(",") if item.strip()}
    saved_paths: list[Path] = []
    if "markdown" in report_formats:
        saved_paths.append(write_markdown_report(result, output.with_suffix(".md")))
    if "json" in report_formats:
        saved_paths.append(write_json_report(result, output.with_suffix(".json")))

    if saved_paths:
        console.print("\nReport saved:")
        for saved_path in saved_paths:
            console.print(f"- {saved_path}")

    exit_code = _determine_exit_code(result, "no-fail" if no_fail else fail_on)
    raise typer.Exit(code=exit_code)


def _determine_exit_code(result, fail_on: str) -> int:
    policy = normalize_severity(fail_on) if fail_on.lower() != "no-fail" else "NO-FAIL"
    if policy == "NO-FAIL":
        return 0
    if result.summary.critical_count:
        if policy in {"CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"}:
            return 2
    if policy in {"HIGH", "MEDIUM", "LOW", "INFO"} and result.summary.high_count:
        return 1
    if policy in {"MEDIUM", "LOW", "INFO"} and result.summary.medium_count:
        return 1
    if policy in {"LOW", "INFO"} and result.summary.low_count:
        return 1
    if policy == "INFO" and result.summary.info_count:
        return 1
    return 0
