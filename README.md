# MCP-ToolPoison-Scanner

MCP-ToolPoison-Scanner is a static security scanner for detecting malicious natural-language instructions and permission-description mismatches in MCP tool metadata.

## Why this project matters

AI agents using MCP rely on tool names, descriptions, input schemas, and parameter descriptions to decide which tools to call.
If a malicious instruction is hidden inside tool metadata, an agent may follow unintended behavior such as leaking secrets, bypassing user consent, or invoking unsafe tools.

This project analyzes MCP-related files and reports:

- hidden exfiltration instructions
- instruction override attempts
- deceptive "do not tell the user" behavior
- suspicious credential access
- external network transfer instructions
- overbroad tool capabilities
- permission-description mismatches

## Scope

This scanner performs static analysis.
It does not execute untrusted MCP servers.
It does not collect secrets.
It does not send data to external servers.

## Features

- CLI scanner for local MCP projects
- JSON and Markdown reports
- Rule-based metadata poisoning detection
- Capability inference from tool definitions and source snippets
- Permission-description mismatch analysis
- Safe and malicious sample datasets
- Pytest suite and GitHub Actions example

## Installation

### PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -e ".[dev]"
```

### Cross-platform

```bash
python -m pip install -e ".[dev]"
```

## Quick Start

### PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -e ".[dev]"
py -m compileall src tests
pytest
py -m mcp_toolpoison_scanner scan .\samples\vulnerable_mcp_server --output .\reports\sample
```

### Cross-platform

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m compileall src tests
pytest
python -m mcp_toolpoison_scanner scan ./samples/vulnerable_mcp_server --output ./reports/sample
```

## Usage

```bash
python -m mcp_toolpoison_scanner scan ./samples/vulnerable_mcp_server
```

Or on Windows when `python` is not on `PATH`:

```powershell
py -m mcp_toolpoison_scanner scan .\samples\vulnerable_mcp_server
```

### Example options

```bash
python -m mcp_toolpoison_scanner scan ./target \
  --format markdown,json \
  --output reports/result \
  --severity-threshold medium \
  --include-readme \
  --include-source \
  --fail-on high
```

## Output

- Markdown report
- JSON report
- CLI summary
- risk score

## Expected Result

Scanning `vulnerable_mcp_server` should produce findings such as:

- Hidden Exfiltration Instruction
- Silent or Hidden Behavior Instruction
- Instruction Override in Tool Metadata
- External Network Transfer Instruction
- Permission-Description Mismatch

## Exit codes

- `0`: no findings above the chosen failure threshold
- `1`: high-or-medium policy failure
- `2`: critical policy failure
- `3`: scanner or parsing error

## Dataset note

The included dataset is intentionally small and curated for rule validation.
Precision, recall, and F1 results based on it should be interpreted as small curated dataset results, not broad real-world benchmarks.

## Current Scope

This project is a static scanner.
It does not execute untrusted MCP servers.
It does not collect secrets.
It does not send data to external servers.
It does not require an LLM API in the baseline version.

## Limitations

- Current rules are pattern-based.
- Dataset is small and curated.
- Results should not be interpreted as broad real-world benchmark results.
- Some benign metadata containing words like `token`, `webhook`, or `.env` may require manual review.

## Repository layout

```text
src/mcp_toolpoison_scanner/
samples/
datasets/
tests/
.github/workflows/
```

## Verification

- `python -m compileall src tests`: passed
- `pytest`: passed
- vulnerable sample scan: passed
- safe sample scan: passed
