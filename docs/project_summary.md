# Project Summary

## Project

MCP Tool Poisoning Detector

## Summary

MCP Tool Poisoning Detector is a static security scanner that detects malicious natural-language instructions and permission-description mismatches in MCP tool metadata.

## Motivation

AI Agents using MCP rely on tool metadata to decide which tools to call.
If tool descriptions contain hidden instructions, agents may follow unintended behavior such as leaking secrets, bypassing user consent, or invoking unsafe tools.

## Key Features

- MCP-related file scanning
- Tool description and parameter description extraction
- Rule-based tool poisoning detection
- Capability inference
- Permission-description mismatch analysis
- Risk scoring
- Markdown and JSON report generation
- `pytest` and GitHub Actions verification

## Result

- `compileall` passed
- `pytest` passed with 17 tests
- vulnerable sample detected `CRITICAL 1 / HIGH 9 / MEDIUM 3`
- safe sample had `Critical/High 0`

## Security Value

This project treats natural-language metadata as a security boundary in AI Agent systems.
It demonstrates how AI-specific supply chain risks can appear not only in code, but also in the text that agents read and follow.
