"""chunkcopy — reference solution. Streaming binary copy via a walrus read-loop."""
from __future__ import annotations


def chunkcopy(src: str, dst: str, chunk_size: int = 65536) -> int:
    total = 0
    with open(src, "rb") as fsrc, open(dst, "wb") as fdst:
        while chunk := fsrc.read(chunk_size):
            fdst.write(chunk)
            total += len(chunk)
    return total
