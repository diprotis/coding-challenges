# Notes — `teeish`

## The idiom

```python
out.write(text)
return text
```

The insight is that a function can do two useful things at once: cause a **side
effect** (writing the copy to `out`) and produce a **return value** (the same text,
so the caller can forward it to `sys.stdout`). That "fork" is the whole idea of
`tee` — one input, two destinations.

## Why `out.write`, not `print`

`print(text, file=out)` would append a newline (`print`'s `end="\n"` default), so
`teeish("no newline here", buf)` would leave `"no newline here\n"` in the buffer —
failing the byte-for-byte contract. `out.write(text)` writes exactly the characters
you pass and nothing else. A copy tool that silently mutates its data isn't a copy
tool.

## Why the destination is "any file object"

The signature takes `out`, not a filename. That's **duck typing** on the file
protocol: anything with a `.write(str)` method works —

- `open("run.log", "w")` — a real file on disk,
- `sys.stdout` — the terminal,
- `io.StringIO()` — an in-memory buffer the tests use to capture and inspect output.

Because the function never opens or closes the destination, the caller owns the
file's lifetime (the `with open(...)` block), and the test can hand in a `StringIO`
and read it straight back with `.getvalue()`. Accepting a stream instead of a path
is a recurring, testability-buying pattern you'll see again with `stdout`/`stderr`
parameters in the `errcat` challenge.

## How it maps to a real tool

This is the core of `tee(1)`. Real `tee` can write to several files at once and also
passes the stream through to its own stdout; `teeish` is the minimal one-destination
version, with "pass through" modelled as the return value. The real CLI wrapper:

```python
import sys
with open(path, "w", encoding="utf-8") as logfile:
    sys.stdout.write(teeish(sys.stdin.read(), logfile))
```

Watch it scroll (stdout) *and* keep the copy (the file) — one input, two outputs.
