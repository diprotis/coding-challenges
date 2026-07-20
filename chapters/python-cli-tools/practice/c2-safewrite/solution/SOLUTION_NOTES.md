# safewrite — solution notes

## The idiom: write-temp-then-rename

```python
directory = os.path.dirname(os.path.abspath(path)) or "."
fd, tmp = tempfile.mkstemp(dir=directory, prefix=".safewrite-", suffix=".tmp")
try:
    with os.fdopen(fd, "w", encoding=encoding, newline="") as f:
        f.write(content)
    os.replace(tmp, path)
except BaseException:
    try:
        os.unlink(tmp)
    except OSError:
        pass
    raise
```

## Why each piece is there

- **`os.replace(src, dst)` is the atomic swap.** On a POSIX filesystem `rename(2)` is
  atomic: the directory entry flips from the old inode to the new one in a single
  step. A reader opening `path` gets either the complete old file or the complete new
  file — there is no instant where it is half-written. (`os.rename` has the same
  guarantee but errors on Windows if the target exists; `os.replace` overwrites on all
  platforms, so it is the right call here.)

- **Same directory, on purpose.** The rename is only atomic *within one filesystem*.
  `tempfile.NamedTemporaryFile()` with no `dir=` lands in `/tmp`, which is frequently a
  separate mount — the "rename" then becomes a copy-then-delete, which is **not**
  atomic and defeats the whole exercise. So the temp file is created with
  `dir=directory`, right next to the target.

- **`tempfile.mkstemp` gives a unique name + an open fd.** It avoids the classic
  race of "pick a name, then open it" (two writers could pick the same name).
  `os.fdopen(fd, "w", ...)` wraps the raw descriptor in a normal text file object so we
  can `.write(str)` with an encoding, and the `with` block flushes and closes it before
  the rename — you must not rename a file you are still writing to.

- **`newline=""` keeps bytes verbatim.** Without it, text mode would translate `"\n"`
  to the platform line ending on write. A config writer wants exactly the bytes it was
  given, so newline translation is disabled.

- **The `except BaseException` cleanup.** If `f.write(content)` raises — e.g. `content`
  has a character the target `encoding` can't represent, so `UnicodeEncodeError` fires —
  we must not leave the staging temp file behind, and we must not touch `path`. The
  cleanup unlinks the temp and re-raises, so the original file is untouched and the
  directory is left exactly as it was. Catching `BaseException` (not just `Exception`)
  means even a `KeyboardInterrupt` between create and rename still cleans up. Because the
  atomic swap only happens on the *success* path, a failure inherently leaves `path`
  alone — that is the atomicity guarantee, not an add-on.

## The real tool

This is exactly how robust software persists state: editors saving a document, package
managers rewriting a lockfile, and databases updating small metadata files all
"write-new-then-rename". Python's own `configparser` docs recommend it, and libraries
like `python-atomicwrites` package precisely this dance. The kernel's rename atomicity
is the load-bearing primitive; `safewrite` is the eight-line wrapper that turns it into
a crash-safe config writer.
