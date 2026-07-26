# k2a — `reencode`  ·  Medium  ·  encodings · bytes · decode/encode

Practice for [Phase 2 — Files: modes, text vs binary, encodings](../../02-files.md).

## The scenario

A partner sends you a data feed encoded as **UTF-16** (a Windows export habit — it
even carries a byte-order mark). Every downstream tool in your pipeline speaks
**UTF-8** only, so somewhere at the edge you need a converter that takes raw bytes in
one encoding and hands back the same text as bytes in another. This is exactly what
`iconv(1)` does on the command line, and what a codec-shim does inside a larger tool.

## The tool

`reencode` is the in-memory core of an encoding converter (`iconv -f UTF-16 -t UTF-8`).
It works on `bytes`, not files — so it is trivially testable and reusable. The real
CLI would just wrap it: read bytes in binary mode, `reencode`, write bytes in binary
mode.

## Signature

```python
def reencode(data: bytes, from_enc: str, to_enc: str) -> bytes:
    ...
```

Decode `data` from `from_enc`, re-encode the resulting text as `to_enc`, return the
new bytes. If `data` is not valid in `from_enc`, let the `UnicodeDecodeError`
propagate — a caller must not receive corrupted output silently.

## Examples

```python
>>> reencode("café".encode("utf-16"), "utf-16", "utf-8")
b'caf\xc3\xa9'
>>> reencode(b"caf\xe9", "latin-1", "utf-8")   # é: 1 byte in latin-1 -> 2 in utf-8
b'caf\xc3\xa9'
>>> reencode(b"", "utf-16", "utf-8")
b''
>>> reencode(b"\xff\xff\xff", "utf-8", "utf-16")
Traceback (most recent call last):
    ...
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte
```

## Constraints

- Standard library only. No files, no `io` needed — pure `bytes` in, `bytes` out.
- Do not catch and swallow decode errors. Invalid source bytes must raise.
- The round trip must be faithful: `reencode(reencode(x, "utf-8", "utf-16"), "utf-16", "utf-8") == x` for any valid UTF-8 `x`.

## Hints

<details><summary>Hint 1</summary>

`bytes` has a `.decode(encoding)` method and `str` has a `.encode(encoding)` method.
This whole tool is the composition of those two.
</details>

<details><summary>Hint 2</summary>

You do not need `try`/`except` at all. `data.decode(from_enc)` already raises
`UnicodeDecodeError` on invalid input — "let it propagate" means *don't* wrap it.
</details>

<details><summary>Hint 3</summary>

Think of `str` as the pivot: bytes → `str` (decode, in the source encoding) → bytes
(encode, in the target encoding). Two lines, or even one.
</details>

## Run the judge

```bash
python3 -m pytest k2a-reencode
```
