from __future__ import annotations

import re


def normalize_text(text: str | None) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def truncate_evidence(text: str, max_length: int = 160) -> str:
    normalized = text.strip()
    if len(normalized) <= max_length:
        return normalized
    head = max_length // 2 - 3
    tail = max_length - head - 3
    return f"{normalized[:head]}...{normalized[-tail:]}"


def line_number_for_substring(text: str, needle: str) -> int | None:
    if not text or not needle:
        return None
    index = text.find(needle)
    if index == -1:
        return None
    return text[:index].count("\n") + 1


def line_number_for_offset(text: str, offset: int) -> int | None:
    if offset < 0:
        return None
    return text[:offset].count("\n") + 1


def compact_evidence_window(text: str, start: int, end: int, width: int = 140) -> str:
    left = max(start - width // 3, 0)
    right = min(end + width // 2, len(text))
    snippet = text[left:right].replace("\n", " ").strip()
    return truncate_evidence(snippet, max_length=width)

