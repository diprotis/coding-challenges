"""ftail — reference solution. Last N lines in constant memory via deque(maxlen)."""
from __future__ import annotations

from collections import deque


def ftail(path: str, n: int = 10) -> list[str]:
    if n <= 0:
        return []
    with open(path, "r", encoding="utf-8") as f:
        tail = deque(f, maxlen=n)   # one pass; keeps only the last n lines
    return [line.rstrip("\n") for line in tail]
