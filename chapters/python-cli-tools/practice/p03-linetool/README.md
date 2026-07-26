# p03 — `linetool`: a line-oriented peek tool (Part A capstone project)

**Combines:** Phase 1 (streams + exit codes) · Phase 2 (encodings) · Phase 3 (lazy reads + constant memory)
· links back to [`03-pathlib-and-scale.md`](../../03-pathlib-and-scale.md)

## The scenario

A data engineer keeps a folder of multi-gigabyte extracts — some UTF-8, some UTF-16 out
of a Windows exporter. All day long they want to *peek*: "what's at the top of this one?"
"what did that job write last?" They don't want a REPL and they don't want to load 8 GB to
see 10 lines. You're giving them one small utility, `linetool`, that does both ends of a
file, gets the encoding right, and behaves like a proper Unix citizen — output on one
stream, errors on another, and an exit code the shell can branch on.

This is the project that ties **all of Part A** together:

- **Phase 3** — it reads **lazily** in head mode and in **constant memory** in tail mode,
  so it works on files far bigger than RAM.
- **Phase 2** — it opens the file with the **caller's encoding**, so a UTF-16 export comes
  out as clean text instead of mojibake or a `UnicodeDecodeError`.
- **Phase 1** — it writes results to an output **stream**, writes errors to an **error
  stream**, and returns an **exit code** (`0` success, `2` on a missing file) — the
  stdout/stderr/exit-code contract, with the streams injected so it's testable.

`argparse` comes in Part B, so `linetool` takes its options as **explicit keyword
arguments**, not a parsed `argv`. You'll wrap it in a real CLI in Phase 4–5.

## Required entry point

```python
from typing import TextIO

def linetool(path: str, *, mode: str, n: int, out: TextIO, err: TextIO,
             encoding: str = "utf-8") -> int:
    """Write the first/last `n` lines of `path` to `out`.

    mode : "head" (first n lines) or "tail" (last n lines)
    n    : how many lines
    out  : text stream to write the selected lines to
    err  : text stream for error messages
    encoding : how to decode the file (e.g. "utf-8", "utf-16")

    Returns 0 on success, 2 if the file does not exist.
    Lines are written verbatim, including their newline terminators.
    """
```

## Milestones

Work them in order — each is one behaviour, and the acceptance suite has a test per
milestone.

1. **Head mode, lazily.** `mode="head"` writes the first `n` lines to `out` and stops
   reading — it must not slurp the whole file. (Reuse the `fhead` idea: `enumerate` + `break`.)
2. **Tail mode, constant memory.** `mode="tail"` writes the last `n` lines to `out`,
   holding at most ~`n` lines at once — never the whole file. (Reuse the `ftail` idea:
   `deque(maxlen=n)`.)
3. **Missing file → stderr + exit 2.** If `path` doesn't exist, write a message naming the
   path to `err`, write nothing to `out`, and return `2`. On success return `0`.
4. **Encoding honoured.** Open the file with `encoding`. A UTF-16 file read with
   `encoding="utf-16"` must come out as correct text.

## One end-to-end example

```python
import io
out, err = io.StringIO(), io.StringIO()
# access.log holds:  GET /\nPOST /login\nGET /health\n
rc = linetool("access.log", mode="head", n=2, out=out, err=err)
assert rc == 0
assert out.getvalue() == "GET /\nPOST /login\n"
assert err.getvalue() == ""
```

## Acceptance

```bash
python3 -m pytest p03-linetool
```

`test_linetool.py` is the acceptance suite: one test per milestone plus edge cases
(empty file, no-final-newline, `n=0`, unknown mode). Ship it green, then read
[`solution/SOLUTION_NOTES.md`](solution/SOLUTION_NOTES.md) for how each piece maps to real
`head`/`tail`.
