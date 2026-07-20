# k3a — `fhead`: preview the top of a huge log

**Difficulty:** Easy · **Concepts:** lazy line iteration · `enumerate` + early `break` · constant memory · [Phase 3 — pathlib & large files](../../03-pathlib-and-scale.md)

## The scenario

The overnight batch left a `requests.log` that's **41 GB**. Something's wrong with
the first few requests and you want to *see* them — but `open(path).read()` would try
to pull 41 GB into RAM and take your laptop down with it. All you need is the top of the
file. That's what `head(1)` does, and it's what you're building: `fhead`.

## The tool

This is Unix [`head`](https://man7.org/linux/man-pages/man1/head.1.html): `head -n 10 file`
prints the first 10 lines and stops. The whole point is that it **reads only as far as it
needs to** — on a 41 GB file, `head` returns instantly because it never touches byte 66000.

## Signature

```python
def fhead(path: str, n: int = 10) -> list[str]:
    """Return the first `n` lines of the text file at `path`, without trailing newlines."""
```

## Examples

Given a file `big.txt` whose contents are:

```
alpha
bravo
charlie
delta
echo
```

```python
fhead("big.txt", 3)     # -> ["alpha", "bravo", "charlie"]
fhead("big.txt", 99)    # -> ["alpha", "bravo", "charlie", "delta", "echo"]   (fewer lines than asked)
fhead("big.txt", 0)     # -> []
fhead("empty.txt")      # -> []                                               (empty file)
```

Note the returned strings have **no** trailing `"\n"`.

## Constraints

- Read the file **lazily**: stop as soon as you have `n` lines. Do **not** call
  `.read()` or `.readlines()` — on the real 41 GB log those slurp the whole thing.
- Read in text mode with UTF-8 (the default).
- `n <= 0` returns `[]`. `n` larger than the file's line count returns every line.
- Strip only the line terminator, not other whitespace: a line `"  hi  \n"` comes back
  as `"  hi  "`.

## Hints

<details><summary>Hint 1 — how do I get lines one at a time?</summary>

A file object is itself an *iterator over lines*. `for line in f:` hands you one line
per loop (including its trailing `"\n"`) and only reads far enough into the file to
produce that line. You never have to load the rest.
</details>

<details><summary>Hint 2 — how do I stop after n?</summary>

`enumerate(f)` pairs each line with its 0-based index. When the index reaches `n`,
`break`. That early `break` is what keeps you from reading the other 41 GB.
</details>

<details><summary>Hint 3 — dropping the newline</summary>

`line.rstrip("\n")` removes a trailing newline (and nothing else) — `str.rstrip` with an
argument strips only the characters you name. Handle the `n <= 0` case before the loop so
you never open-and-scan for nothing.
</details>

## Run the judge

```bash
python3 -m pytest k3a-fhead
```

Green? Then read [`solution/SOLUTION_NOTES.md`](solution/SOLUTION_NOTES.md).
