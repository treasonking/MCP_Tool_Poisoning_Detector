# Architecture

## Analysis Pipeline

```text
Input Directory
    ↓
File Collector
    ↓
Metadata Extractors
    ↓
Rule Engine
    ↓
Capability Analyzer
    ↓
Mismatch Analyzer
    ↓
Risk Score Builder
    ↓
Markdown / JSON Report
```

## Components

| Component | Role |
|---|---|
| File Collector | 분석 대상 파일 수집 |
| Extractors | JSON, YAML, TOML, Markdown, Python, TypeScript에서 metadata 추출 |
| Rule Engine | `default_rules.yaml` 기반 패턴 탐지 |
| Capability Analyzer | `file_read`, `network_request`, `credential_access` 등 capability 추론 |
| Mismatch Analyzer | tool 설명과 capability 간 불일치 탐지 |
| Risk Score Builder | finding severity와 위험 조합 기반 점수 계산 |
| Reporters | Markdown과 JSON 결과 생성 |

## Design Decision

Baseline scanner is offline and rule-based.
The scanner does not execute MCP servers.
LLM-assisted review is intentionally left as future work.
Static analysis is prioritized for safety, reproducibility, and CI integration.

