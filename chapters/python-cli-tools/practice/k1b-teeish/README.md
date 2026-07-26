# k1b — `teeish`

**Difficulty:** Medium · **Concepts:** stdout vs. a file object, a stream that forks · **Phase:** [01 — Streams & exit codes](../../01-streams.md)

## The scenario

You're running a long data job and you want two things at once from its output: you
want to **watch it scroll** in your terminal *and* you want a **copy saved to disk**
for the post-mortem. Redirecting with `> run.log` gives you the file but a blank
terminal; not redirecting gives you the scroll but no file. What you want is a **T
junction** in the pipe — one input, two outputs:

```bash
long_job | teeish run.log        # see it AND save it
```

That's exactly what the real `tee(1)` does (named after a plumber's T-fitting).
You're building its heart: a function that takes some text and a writable
destination, writes the text to that destination, **and hands the same text back**
so the caller can also send it on to stdout. One value in, the same value both
saved and returned.

## The tool

Mirrors `tee(1)`. The CLI wrapper would open the log file, call
`teeish(sys.stdin.read(), logfile)`, then `sys.stdout.write(...)` the return value —
so the operator sees the stream *and* the file captures it. Here the destination is
any writable text file object, which makes it trivial to test with `io.StringIO`.

## Signature

```python
def teeish(text: str, out) -> str:
    """Write TEXT to the file object OUT and return TEXT unchanged."""
```

`out` is any object with a `.write(str)` method opened in text mode — a real file
from `open(..., "w")`, `sys.stdout`, or an `io.StringIO` in the tests.

## Examples

```python
import io

buf = io.StringIO()
returned = teeish("run started\n", buf)
# buf now holds a copy...
assert buf.getvalue() == "run started\n"
# ...and the same text came back for the caller to forward to stdout:
assert returned == "run started\n"
```

```python
import io
buf = io.StringIO()
assert teeish("", buf) == ""          # empty input: nothing written, "" returned
assert buf.getvalue() == ""
```

## Constraints

- After the call, the text written to `out` must **equal** the value returned, which
  must **equal** the input `text`. All three identical.
- Do not add, trim, or transform anything — no extra newline, no `str.strip()`.
  Multi-line input is copied byte-for-byte.
- Don't open or close any files; `out` is handed to you already open. Standard
  library only.

## Hints

<details><summary>Hint 1 — the whole body is two statements</summary>

Write to `out`, then return `text`. That's it. The "trick" is realising a function
can *both* cause a side effect (writing) *and* return a value the caller uses.
</details>

<details><summary>Hint 2 — which write method?</summary>

A text file object has `.write(s)` which writes the string as-is (unlike `print`,
which appends a newline). Use `out.write(text)` so nothing extra sneaks in.
</details>

## Run the judge

```bash
python3 -m pytest k1b-teeish
```
