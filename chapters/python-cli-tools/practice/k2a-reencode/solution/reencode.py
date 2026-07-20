"""reencode — convert bytes from one text encoding to another (reference)."""
from __future__ import annotations


def reencode(data: bytes, from_enc: str, to_enc: str) -> bytes:
    """Decode DATA using FROM_ENC, re-encode the text as TO_ENC, return bytes.

    The whole tool is one round trip through `str`: bytes -> str -> bytes.
    `bytes.decode` raises UnicodeDecodeError on input that is invalid in
    FROM_ENC; we let it propagate so the caller learns the feed is malformed
    rather than silently shipping garbage downstream.
    """
    text = data.decode(from_enc)
    return text.encode(to_enc)
