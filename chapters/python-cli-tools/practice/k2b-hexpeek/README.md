# k2b — `hexpeek`  ·  Medium  ·  binary mode · bytes · file I/O

Practice for [Phase 2 — Files: modes, text vs binary, encodings](../../02-files.md).

## The scenario

Something dropped a file called `download.dat` in your inbox with no extension and no
docs. Is it a PNG? A gzip? A Java class file? A UTF-16 text export? The fastest way to
find out is to look at the **magic number** — the first few bytes almost every binary
format stamps at offset 0. A PNG starts `89 50 4e 47`, a Java class file starts
`ca fe ba be`, a ZIP starts `50 4b 03 04`. You want a one-liner that prints those
leading bytes as hex so you can eyeball them (this is what `xxd`, `hexdump -C`, and the
`file` command lean on).

## The tool

`hexpeek` is a stripped-down `xxd`/`hexdump`: give it a path and it hands back the first
`n` bytes as a hex string. Because magic numbers are raw bytes — not text — this tool
**must** read in binary mode. Open the same file in text mode and Python would try to
decode it (crashing on non-UTF-8 bytes) and would rewrite `\r\n` as `\n`, corrupting the
very bytes you are trying to inspect.

## Signature

```python
def hexpeek(path: str, n: int = 16) -> str:
    ...
```

Read the first `n` bytes of the file at `path` in binary mode, return them as a
lowercase, space-separated hex string. `n` defaults to 16.

## Examples

```python
>>> hexpeek("class.bin")          # file contains bytes ca fe ba be
'ca fe ba be'
>>> hexpeek("img.png")            # the 8-byte PNG signature
'89 50 4e 47 0d 0a 1a 0a'
>>> hexpeek("data.bin", 4)        # file is 01 02 03 04 05 06 07 08
'01 02 03 04'
>>> hexpeek("short.bin", 100)     # file is only 3 bytes long
'01 02 03'
>>> hexpeek("any.bin", 0)
''
```

## Constraints

- **Binary mode.** Read bytes, not text. No decoding, no newline translation.
- Each byte is exactly two lowercase hex digits, zero-padded: `0x0a` → `"0a"`, not
  `"a"`; `0xff` → `"ff"`, not `"FF"`.
- Bytes are separated by a single space; no leading/trailing space.
- `n` larger than the file returns only the bytes that exist. `n == 0` and an empty
  file both return `""`.
- Standard library only.

## Hints

<details><summary>Hint 1</summary>

`open(path, "rb")` gives you a binary file whose `.read(n)` returns a `bytes` object of
at most `n` bytes. Iterating a `bytes` object yields `int`s in `0..255`.
</details>

<details><summary>Hint 2</summary>

The format spec `f"{b:02x}"` renders an integer `b` as two lowercase hex digits,
zero-padded. Build the pieces, then `" ".join(...)` them.
</details>

<details><summary>Hint 3</summary>

`f.read(n)` already does the "at most n" clamping for you — you don't need to check the
file's length, and `n == 0` naturally yields `b""` which joins to `""`.
</details>

## Run the judge

```bash
python3 -m pytest k2b-hexpeek
```
