"""fhead — reference solution. First N lines, read lazily."""
from __future__ import annotations


def fhead(path: str, n: int = 10) -> list[str]:
    if n <= 0:
        return []
    out: list[str] = []
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i >= n:
                break               # <-- the whole point: stop reading here
            out.append(line.rstrip("\n"))
    return out
