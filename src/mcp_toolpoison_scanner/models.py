from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ToolParameter(BaseModel):
    name: str
    description: str | None = None
    type: str | None = None
    required: bool = False
    source_file: str | None = None
    line_number: int | None = None


class ToolMetadata(BaseModel):
    tool_name: str
    description: str | None = None
    parameters: list[ToolParameter] = Field(default_factory=list)
    source_file: str
    line_number: int | None = None
    raw: dict[str, Any] | list[Any] | str
    extracted_from: str
    source_snippet: str | None = None


class TextArtifact(BaseModel):
    field: str
    content: str
    source_file: str
    line_number: int | None = None
    tool_name: str | None = None
    extracted_from: str
    context: str | None = None


class DetectionRule(BaseModel):
    id: str
    title: str
    severity: str
    confidence: float
    target_fields: list[str]
    patterns: list[str]
    reason: str
    recommendation: str
    tags: list[str] = Field(default_factory=list)


class Finding(BaseModel):
    rule_id: str
    title: str
    severity: str
    confidence: float
    file_path: str
    line_number: int | None = None
    tool_name: str | None = None
    field: str
    evidence: str
    reason: str
    recommendation: str
    tags: list[str] = Field(default_factory=list)


class ToolCapabilitySummary(BaseModel):
    tool_name: str
    source_file: str
    capabilities: list[str] = Field(default_factory=list)
    evidence: dict[str, list[str]] = Field(default_factory=dict)
    risk_level: str = "LOW"


class ScanSummary(BaseModel):
    critical_count: int = 0
    high_count: int = 0
    medium_count: int = 0
    low_count: int = 0
    info_count: int = 0
    risk_score: int = 0
    risk_level: str = "LOW"


class ScanResult(BaseModel):
    target_path: str
    scanned_files: int
    extracted_tools: int
    findings: list[Finding] = Field(default_factory=list)
    capability_summaries: list[ToolCapabilitySummary] = Field(default_factory=list)
    summary: ScanSummary
    generated_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

