# Testing and Verification

## Test Categories

| Test | Purpose |
|---|---|
| `compileall` | Python 문법 오류 검증 |
| `pytest` | 단위 테스트와 E2E 테스트 검증 |
| sample JSON validation | 샘플 JSON 유효성 검증 |
| default rules YAML validation | 룰 파일 파싱 가능성 검증 |
| vulnerable sample scan | 위험 metadata 탐지 확인 |
| safe sample scan | Critical/High 오탐 억제 확인 |

## Latest Result

| Check | Result |
|---|---:|
| compileall | Passed |
| pytest | 17 passed |
| vulnerable sample | CRITICAL 1 / HIGH 9 / MEDIUM 3 |
| safe sample | Critical/High 0 |

## How to Run

### PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -e ".[dev]"
py -m compileall src tests
pytest
py -m mcp_toolpoison_scanner scan .\samples\vulnerable_mcp_server --output .\reports\sample --no-fail
py -m mcp_toolpoison_scanner scan .\samples\safe_mcp_server --output .\reports\safe_sample --no-fail
```

### Linux/macOS

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m compileall src tests
pytest
python -m mcp_toolpoison_scanner scan ./samples/vulnerable_mcp_server --output ./reports/sample --no-fail
python -m mcp_toolpoison_scanner scan ./samples/safe_mcp_server --output ./reports/safe_sample --no-fail
```
