from __future__ import annotations


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    # Lightweight estimate: ~4 chars/token for English code/comment mix.
    return max(1, len(text) // 4)
