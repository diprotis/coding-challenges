# k3b — `ftail`: the LAST N lines of a file you can't hold

**Difficulty:** Hard · **Concepts:** constant-memory tail · `collections.deque(maxlen=…)` · single-pass iteration · [Phase 3 — pathlib & large files](../../03-pathlib-and-scale.md)

## The scenario

A service just crashed. The interesting part of a log is almost always the **end** —
the last thing it did before it died. You want `tail -n 20 service.log`. But the log is
9 GB and `fhead`'s trick (stop early) doesn't help you here: the last lines are at the
*far end*, so you have to get past all 9 GB somehow. The catch that makes this Hard:
**you still can't hold the whole file in memory.** Build `ftail`.

## The tool

This is Unix [`tail`](https://man7.org/linux/man-pages/man1/tail.1.html): `tail -n 20 file`
prints the final 20 lines. Unlike `head`, `tail` has to reach the end of the file — the
skill is doing that in **constant memory**, remembering only the last `n` lines as you go,
not all of them.

## Signature

```python
def ftail(path: str, n: int = 10) -> list[str]:
    """Return the last `n` lines of the text file at `path`, without trailing newlines."""
```

## Examples

Given a file `log.txt` whose contents are:

```
alpha
bravo
charlie
delta
echo
```

```python
ftail("log.txt", 2)     # -> ["delta", "echo"]
ftail("log.txt", 99)    # -> ["alpha", "bravo", "charlie", "delta", "echo"]   (fewer lines than asked)
ftail("log.txt", 1)     # -> ["echo"]
ftail("empty.txt")      # -> []                                               (empty file)
```

Returned strings have **no** trailing `"\n"`.

## Constraints

- **Constant memory in `n`, not in file size.** You may make a single forward pass over
  the file, but you may hold at most about `n` lines at once — never the whole file. A
  solution that does `f.readlines()[-n:]` fails the spirit of the exercise (it loads all
  9 GB first).
- Text mode, UTF-8. Strip only the trailing `"\n"`.
- `n <= 0` returns `[]`. `n` ≥ the file's line count returns every line, in order.
- A file whose last line has **no** trailing newline must still include that last line.

## Hints

<details><summary>Hint 1 — what data structure "remembers only the last n"?</summary>

You want a buffer that, once it holds `n` items, drops the *oldest* every time you add a
new one — a fixed-size FIFO window. The standard library has exactly this, and feeding it
a whole iterable keeps only the tail. Look in `collections`.
</details>

<details><summary>Hint 2 — the one-liner</summary>

`collections.deque(f, maxlen=n)` consumes the file line by line and keeps only the last
`n` lines — a single pass, at most `n` lines resident. Then strip the newlines. Guard
`n <= 0` first (a `deque(maxlen=0)` keeps nothing, but returning `[]` early is clearer).
</details>

## Run the judge

```bash
python3 -m pytest k3b-ftail
```

Green? Then read [`solution/SOLUTION_NOTES.md`](solution/SOLUTION_NOTES.md).
