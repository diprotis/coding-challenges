# c3 — `chunkcopy`: move a file bigger than memory

**Difficulty:** Hard (challenge) · **Concepts:** binary chunked I/O · the walrus read-loop · byte-exact copies · [Phase 3 — pathlib & large files](../../03-pathlib-and-scale.md)

## The situation

A nightly job hands you a 6 GB database export and asks you to stage a copy on another
volume before it's processed. The machine has 4 GB of RAM. `dst.write_bytes(src.read_bytes())`
is out of the question — that reads the whole 6 GB into a `bytes` object first and the
process dies before it writes a single byte. And the file isn't text: it's a binary blob,
so decoding it as UTF-8 would corrupt it (and blow up on the first non-UTF-8 byte anyway).

You need a copy that streams the file through a small fixed-size buffer, byte for byte,
never holding more than one buffer's worth in memory — and reports how many bytes it
moved so the job can log it and sanity-check against the source size.

Build `chunkcopy`. It must work for a file of any size on a machine with far less RAM,
and it must produce a copy that is **identical to the source, byte for byte** — every
byte value, including nulls and high bytes, in the right order.

## Required entry point

```python
def chunkcopy(src: str, dst: str, chunk_size: int = 65536) -> int:
    """Copy the file at `src` to `dst` in binary chunks of `chunk_size` bytes.
    Return the total number of bytes copied."""
```

## One end-to-end example

```python
# src holds b"\x00\x01\x02...\xff" repeated — 3 MB of arbitrary binary
n = chunkcopy("export.bin", "staged.bin", chunk_size=65536)
# staged.bin is now a byte-for-byte duplicate of export.bin
assert n == 3_000_000
assert open("staged.bin", "rb").read() == open("export.bin", "rb").read()
```

## Constraints

- Open both files in **binary** mode. No text, no encoding, no decoding.
- Never hold more than one chunk (`chunk_size` bytes) in memory at a time — no
  `read()`-the-whole-thing, no accumulating the file in a list.
- Return the exact total bytes written.
- `chunk_size` is a positive int; the default (65536 = 64 KiB) is a sane real-world size.

<details><summary>Hint (one only)</summary>

The read-until-empty loop is cleaner with the walrus operator:
`while chunk := f.read(chunk_size):`. A binary read at EOF returns `b""`, which is falsy,
so the loop ends on its own.
</details>

## Run the judge

```bash
python3 -m pytest c3-chunkcopy
```

The judge checks byte-exactness and the returned count across a few file shapes — some of
which won't be the tidy case you first imagine. Green? Read
[`solution/SOLUTION_NOTES.md`](solution/SOLUTION_NOTES.md).
