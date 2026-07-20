# hexpeek — solution notes

## The idiom

```python
with open(path, "rb") as f:
    data = f.read(n)
return " ".join(f"{b:02x}" for b in data)
```

Three ideas, each a Phase 2 beat:

1. **`"rb"` — binary mode.** This is the whole point of the kata. Binary mode returns
   `bytes` with no decoding and no newline translation, so you see exactly what is on
   disk. Text mode would (a) try to decode the bytes as UTF-8 and raise
   `UnicodeDecodeError` on a real PNG, and (b) rewrite `\r\n` → `\n`, corrupting the
   peek. Magic numbers are bytes, so you read bytes.

2. **`f.read(n)` clamps for free.** `read(n)` returns *at most* `n` bytes. Ask for 100
   bytes of a 3-byte file and you get 3; ask for 0 and you get `b""`. No length check,
   no slicing, no edge-case branch.

3. **`f"{b:02x}"` formats one byte.** Iterating `bytes` yields `int`s. The `02x` format
   means "hex, lowercase, at least 2 digits, zero-padded" — so `10` → `"0a"` and `255`
   → `"ff"`. `" ".join(...)` over the generator gives the final string, and an empty
   `bytes` joins to `""` automatically.

## The `with` block

Even for a one-shot read, `with open(...)` closes the file on the way out — including
if `read` raised. That is the Phase 2 context-manager habit: you never write a bare
`f = open(...)` without a matching `close`, because `with` does it for you on every
exit path.

## The real tool

This is `xxd`/`hexdump -C` and the `file` command's first move. Format-detection
libraries (Python's `imghdr` before it was removed, `python-magic`, libmagic) all start
by reading a handful of bytes at offset 0 and matching them against a table of magic
numbers. `hexpeek` is the "read the raw prefix" half of that; the capstone `peek`
tool later in this chapter builds a type guess on top of exactly this.
