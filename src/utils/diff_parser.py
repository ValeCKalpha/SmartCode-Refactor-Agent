from __future__ import annotations


def parse_git_diff(raw_diff: str) -> str:
    cleaned = raw_diff.strip()
    if not cleaned:
        return "EMPTY_DIFF"
    return cleaned
