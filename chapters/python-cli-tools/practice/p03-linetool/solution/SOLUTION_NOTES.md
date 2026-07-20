# `linetool` — solution notes

`linetool` is the Part A project because it needs one idea from each phase, and the shape
of the function is what makes all three testable at once.

## How each phase shows up

**Phase 3 — scale.** Two code paths, two techniques:

```python
if mode == "head":
    for i, line in enumerate(f):
        if i >= n: break        # lazy: reads only ~n lines, whatever the file size
        out.write(line)
else:  # tail
    for line in deque(f, maxlen=n):   # constant memory: keeps only the last n lines
        out.write(line)
```

Head stops early (the `fhead` idiom); tail slides a fixed-size window (the `ftail` idiom).
Neither ever holds the whole file, so `linetool` works on an 8 GB extract on a laptop.

**Phase 2 — encoding.** `open(path, "r", encoding=encoding)` decodes with the caller's
codec. Point it at a UTF-16 Windows export with `encoding="utf-16"` and you get real text;
open that same file as UTF-8 and you'd get mojibake or a `UnicodeDecodeError`. The default
is `"utf-8"`, the right default for most files today.

**Phase 1 — the stream/exit-code contract.** Results go to `out`, errors go to `err`, and
the return value is the process exit code: `0` for success, `2` for "you asked for
something I can't do" (missing file, unknown mode — the same code `argparse` uses for
usage errors). Injecting `out` and `err` instead of hard-coding `sys.stdout`/`sys.stderr`
is what lets the acceptance suite hand in `io.StringIO()` and read back exactly what each
stream received. In a real CLI (Phase 4–5) you'd call
`linetool(path, mode=..., n=..., out=sys.stdout, err=sys.stderr)` and
`raise SystemExit(rc)`.

## Design choices worth noticing

- **Lines are written verbatim** — including their `"\n"`, and *not* inventing one for a
  file whose last line lacks it. That's exactly what `head`/`tail` do: they reproduce the
  bytes, they don't reformat them. (Contrast the `fhead`/`ftail` katas, which *return*
  stripped strings; a writer tool should pass the terminators straight through.)
- **Validate before opening.** The bad-mode check comes first so an unknown mode never
  even tries to open a file.
- **`with f:`** guarantees the handle closes on every path, including the early `n <= 0`
  return.
- **`n <= 0` writes nothing** and still succeeds — a zero-line request isn't an error.

## The real tools it mirrors

`linetool path --mode head -n 20` is `head -n 20 path`; `--mode tail` is `tail -n 20 path`.
Real `head` and `tail` do exactly this: sequential lazy read for the head, remember-only-
the-tail for the tail, bytes reproduced verbatim, errors on stderr, and an exit code the
shell can test with `&&`/`||`. You've now built the engine; Part B bolts a proper argument
parser onto the front of it.
