# `ftail` — solution notes

## The idiom

```python
from collections import deque

with open(path, "r", encoding="utf-8") as f:
    tail = deque(f, maxlen=n)     # single pass, at most n lines resident
return [line.rstrip("\n") for line in tail]
```

A `deque` (double-ended queue) with `maxlen=n` is a **fixed-size sliding window**: once
it holds `n` items, every `append` pushes out the item at the *other* end. Constructing
one directly from an iterable (`deque(f, ...)`) consumes the whole iterable through that
window — so after the loop it holds exactly the last `n` lines, and never held more than
`n + 1` at any instant. Memory is O(n), independent of file size. That's how you tail a
9 GB log on an 8 GB laptop.

The lines come out already in order (oldest-of-the-tail first), so a plain list
comprehension with `rstrip("\n")` finishes the job.

## Why not the "obvious" ways

- **`f.readlines()[-n:]`** — correct output, but it builds a list of *every* line first.
  On the 9 GB log that's an instant OOM. It fails the constraint even though it would
  pass a small-file judge.
- **`f.read().splitlines()[-n:]`** — same problem, plus it slurps the bytes too.
- **`seek` from the end** — the genuinely-O(n)-*bytes* approach real `tail` uses: seek to
  near the end, read backwards in blocks until you've counted `n` newlines. It's faster
  on truly enormous files (it doesn't walk the whole thing), but it's fiddly to get right
  across encodings and partial final lines. `deque(maxlen=n)` makes one clean forward
  pass and is the idiomatic Python answer when a full read is affordable in *time* but not
  in *memory*. Phase 3 shows the `seek`/`tell` primitives if you want to build the
  backwards-scan version.

## Why it maps to the real tool

GNU `tail` does the backwards-`seek` trick for speed; the *contract* — remember only the
tail, not the whole file — is identical. `deque(maxlen=n)` is the one-liner every Python
programmer reaches for when they need "the last N of a stream I can only read once."
