# reencode — solution notes

## The idiom

```python
return data.decode(from_enc).encode(to_enc)
```

Two method calls with `str` as the pivot. Bytes have no encoding attached to them —
they are just numbers. Only when you `.decode()` do you assert "these bytes *mean*
text under this codec"; only when you `.encode()` do you turn text back into bytes
under a (possibly different) codec. `reencode` is literally that decode-then-encode
sandwich.

## Why let the error propagate

The task says invalid source bytes must raise `UnicodeDecodeError`. The idiomatic
move is to do **nothing** — `.decode()` already raises. Wrapping it in
`try/except` to return `b""` or `None` would be *worse* than useless: the caller
would ship silently-truncated data downstream and never know the feed was malformed.
"Let it propagate" is a deliberate design choice, not laziness — fail loud at the
boundary.

## The real tool

This is the beating heart of `iconv(1)` (`iconv -f UTF-16 -t UTF-8 in > out`) and of
Python's own `codecs` module. A file-based CLI wrapper is only a few lines more:

```python
raw = open(src, "rb").read()          # binary in — no decoding yet
open(dst, "wb").write(reencode(raw, "utf-16", "utf-8"))   # binary out
```

Note the binary reads/writes: you must **not** let text mode decode for you here,
because the whole point is that you control which codec is applied. That is the
Phase 2 lesson in one function — `str` is decoded text, `bytes` is what is actually
on the wire, and re-encoding is a trip through `str` and back.
