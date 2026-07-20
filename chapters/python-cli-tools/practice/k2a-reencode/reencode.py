"""reencode — convert bytes from one text encoding to another.

Reader: implement `reencode` so test_reencode.py passes. See README.md.
"""
from __future__ import annotations


def reencode(data: bytes, from_enc: str, to_enc: str) -> bytes:
    """Decode DATA using FROM_ENC, re-encode the text as TO_ENC, return bytes.

    A byte sequence that is not valid in FROM_ENC should raise
    UnicodeDecodeError (let it propagate). See README.md for examples.
    """
    raise NotImplementedError("implement me — see README.md")
