# `chunkcopy` — solution notes

## The idiom

```python
with open(src, "rb") as fsrc, open(dst, "wb") as fdst:
    while chunk := fsrc.read(chunk_size):
        fdst.write(chunk)
        total += len(chunk)
```

- **Binary mode (`"rb"`/`"wb"`)** hands you `bytes` and touches nothing — no decode, no
  newline translation. A byte in is the same byte out, which is the only way a copy of a
  database export or an image is *correct*.
- **`f.read(chunk_size)`** reads *at most* `chunk_size` bytes and returns fewer at the end
  of the file — so the final chunk is naturally a short one. You don't special-case it;
  you just write whatever came back. `total += len(chunk)` counts the real bytes moved,
  so the count is right whether or not `chunk_size` divides the file size.
- **The walrus `:=`** assigns the read result to `chunk` *and* tests it in one place. At
  EOF `read` returns `b""`, which is falsy, so the loop stops. Without the walrus you'd
  write the clumsier `chunk = f.read(...)` / `while chunk:` / re-read-at-the-bottom dance.

Peak memory is one chunk — 64 KiB by default — no matter how big the file is. That's the
whole game: the file streams through a small window (see the chunked-read figure in Phase
3), so a 6 GB file copies fine in 4 GB of RAM.

## The edges the judge probes

- **`chunk_size` doesn't divide the file** → the last `read` returns a partial chunk;
  counting `len(chunk)` (not assuming a full `chunk_size`) keeps the total exact.
- **Empty file** → the first `read` returns `b""`, the loop body never runs, but the
  `open(dst, "wb")` already created (and truncated) the destination, so you get an empty
  file and a return of `0`.
- **Non-UTF-8 bytes** (`0x80`–`0x8f`, `0xff`, nulls) → fine in binary mode; a text-mode
  copy would raise `UnicodeDecodeError` or mangle bytes.
- **Existing/longer destination** → `"wb"` truncates on open, so stale trailing bytes
  can't survive.

## Why it maps to the real tool

This is the core of `shutil.copyfileobj` (which is what `shutil.copy` calls under the
hood) and of how `cp`, `dd`, and streaming uploads to S3 all work: a fixed-size buffer
sliding over an arbitrarily large file. Once you've written this loop you understand why
none of those tools care how big the file is.
