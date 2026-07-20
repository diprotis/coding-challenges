# Phase 3 — `pathlib` & large files

> **In one line:** treat paths as structured objects, and read files *lazily* so a program's memory stays flat no matter how big the file gets. **Assumes:** phase 2 (`for line in f` iterates a file one line at a time — hold that thought; here it becomes the tool).

Your log-processing script sails through the test fixtures. Then it meets production: a `requests.log` that grew to **10 GB** overnight. You run it, and forty seconds later the machine locks up, the fans scream, and the OOM killer takes the process out. You didn't write a bug — you wrote `data = open(path).read()`, and on an 8 GB laptop that single line asked for 10 GB of RAM. This phase is about the one habit that separates a toy from a tool: never load a file you can't afford to hold. And on the way, we retire the other fragile thing in that line — the path as a hand-spliced string.

## 3.1 `pathlib.Path` — a path is an object, not a string

**Intuition.** A filesystem path has *structure* — a parent directory, a filename, a stem, an extension — but a plain string hides all of it behind manual slicing and `os.path.join` calls that differ per OS. `pathlib.Path` makes that structure first-class: you build paths with the `/` operator, split them with attributes, and ask them questions (`.exists()`, `.is_file()`) directly. One object, cross-platform, no separator-guessing.

**Worked example.** Build a path, then take it apart. Verified on CPython 3.12:

```python
from pathlib import Path

p = Path("/home/data/logs") / "access.log"   # '/' joins — no os.path.join, no manual sep
p.name      # 'access.log'   the final component
p.stem      # 'access'       name without the last suffix
p.suffix    # '.log'         the extension (with the dot)
p.parent    # Path('/home/data/logs')
p.parts     # ('/', 'home', 'data', 'logs', 'access.log')
```

The `/` operator is doing real work: `Path("a") / "b" / "c.txt"` builds `a/b/c.txt` on Unix and `a\b\c.txt` on Windows — you never touch a separator. Compare the string world: `os.path.join("/home/data/logs", "access.log")`, `os.path.basename(...)`, and `os.path.splitext(...)[1]` — three different functions to do what `.name` and `.suffix` do as attributes.

**Diagram.**

![One Path dissected: .parent is the directory, .name is the final component, which splits into .stem (access) and .suffix (.log). A Path is structured, not a string you slice by hand.](assets/figures/fig-3-path-anatomy.png)

**Code anchor.** The methods you'll actually reach for, all on `Path`:

```python
Path("notes.txt").read_text(encoding="utf-8")   # whole file -> str  (opens+reads+closes)
Path("out.txt").write_text("hi", encoding="utf-8")
Path("photo.png").read_bytes()                   # whole file -> bytes
Path("/etc/hosts").exists()                       # True/False
Path("/etc/hosts").is_file()                      # True/False (vs .is_dir())
list(Path("logs").iterdir())                      # every entry in a directory
list(Path("logs").glob("*.txt"))                  # just the .txt files (non-recursive)
list(Path("logs").glob("**/*.txt"))               # recursive
Path("logs/../logs/access.log").resolve()         # absolute, symlinks + '..' collapsed
```

Note `read_text`/`write_text` still take `encoding=` — Phase 2's rule didn't go away, it just moved onto `Path`. And `glob` returns `Path` objects, so you can pipe them straight into more `Path` work.

> **Quick check:** You have `p = Path("data") / "2026" / "q3.csv"`. What are `p.suffix`, `p.stem`, and `str(p.parent)`? <details><summary>Answer</summary>`p.suffix == '.csv'`, `p.stem == 'q3'`, `str(p.parent) == 'data/2026'`. `.stem` is the name minus the *last* suffix, `.suffix` is that last extension including the dot, and `.parent` drops the final component. (For a double extension like `archive.tar.gz`, `.suffix` is just `'.gz'`; `.suffixes` gives the whole `['.tar', '.gz']`.)</details>

## 3.2 The memory trap — the core lesson

**Intuition.** `f.read()` and `f.readlines()` are *eager*: they pull the **entire** file into one object before you touch a byte of it. Peak memory equals the file size — O(file). Iterating the file object (`for line in f`) is *lazy*: the file object is an iterator that reads a small buffer (~8 KB) at a time and hands you one line per loop, discarding it before fetching the next. Peak memory equals **one line** — O(1), independent of file size. This is the single most important habit in file-handling code.

**Worked example — the 10 GB log.** You need to scan `requests.log` (10 GB) on a laptop with 8 GB of RAM:

- `text = f.read()` — asks for a single 10 GB `str`. It exceeds RAM, the OS starts swapping to disk, then the OOM killer terminates you. **Dead before line 1.**
- `lines = f.readlines()` — same disaster: a list of ~80 million line strings, all resident at once.
- `for line in f:` — holds one line (a few hundred bytes) plus the ~8 KB read buffer. **Peak memory ~100 KB whether the file is 10 MB or 10 GB.** It runs to completion, slowly but safely.

The crossover is stark: `.read()`'s memory cost is a diagonal that crosses an 8 GB ceiling the moment the *file* hits 8 GB, while iteration is a flat line hugging zero.

**Diagram.**

![Peak RAM vs file size, log-log: f.read() climbs the diagonal (peak RAM = file size, O(file)) and crosses the 8 GB ceiling at an 8 GB file, after which the process is OOM-killed; for-line iteration is a flat line at ~100 KB regardless of size (O(1)). Iteration is O(1) memory; slurping is O(file).](assets/figures/fig-3-memory-vs-size.png)

**Code anchor.** The two lines, side by side — the difference is everything:

```python
# DON'T on a big file: peak memory = file size
text = Path("requests.log").read_text(encoding="utf-8")   # or f.read() / f.readlines()

# DO: peak memory = one line, no matter how big the file is
with open("requests.log", encoding="utf-8") as f:
    for line in f:                     # lazy: one line at a time
        if "ERROR" in line:
            handle(line)
```

Slurping isn't *wrong* — for a 2 KB config file it's the clearest thing you can write. The rule is proportional: **if the file could be bigger than you'd want in RAM, iterate.** When in doubt, iterate; it's never the wrong default.

> **Quick check:** `for line in f` and `f.readlines()` both give you every line. Why is only one safe on a 10 GB file? <details><summary>Answer</summary>`f.readlines()` builds a *list of all lines* first — every line resident simultaneously, so peak memory is the whole file (plus list overhead). `for line in f` pulls one line, lets you process it, then *discards it* before reading the next, so only one line is ever live. Same output, O(file) vs O(1) memory.</details>

## 3.3 Chunked binary reading — when there are no lines

**Intuition.** Line iteration assumes *lines*. Binary files (images, archives, database dumps) have no newlines to split on — and even a text file could have a pathological multi-gigabyte "line" with no `\n`. The general lazy read is a **fixed-size chunk**: read `N` bytes, process them, repeat, so only one chunk is ever live. A chunk around 64 KiB (65536) is the sweet spot — big enough that you're not paying per-read overhead, small enough to stay negligible in memory.

**Worked example.** Copy a file by streaming 64 KiB windows over it. The Pythonic loop uses the **walrus operator** `:=`, which assigns *and* tests in one place; a binary `read` at EOF returns the falsy `b""`, so the loop ends itself:

```python
with open(src, "rb") as fin, open(dst, "wb") as fout:
    while chunk := fin.read(65536):    # read up to 64 KiB; b"" at EOF stops the loop
        fout.write(chunk)
```

The last chunk is naturally short (the file rarely divides evenly by 65536) — `read` just returns fewer bytes, and you write whatever came back. No special case. Peak memory is one chunk.

**Diagram.**

![A 10 GB source file feeds a single 64 KiB buffer that is written out and then overwritten by the next chunk, into a 10 GB destination. Only one chunk is ever live, so memory stays flat regardless of file size.](assets/figures/fig-3-chunked-read.png)

**Code anchor — the other idiom.** Before the walrus (Python 3.8+), the same loop was written with a two-argument `iter`, which calls a function repeatedly until it returns a *sentinel*. You'll still see it in the wild:

```python
from functools import partial
with open(src, "rb") as f:
    for chunk in iter(partial(f.read, 65536), b""):   # call f.read(65536) until it returns b""
        process(chunk)
```

`iter(callable, sentinel)` turns "call this until it returns `b""`" into an iterator. It's exactly what `shutil.copyfileobj` does internally.

## 3.4 `seek` and `tell` — random access

**Intuition.** A file object keeps a *cursor* — a byte offset where the next read happens. `f.tell()` reports it; `f.seek(offset, whence)` moves it. `whence` picks the origin: `os.SEEK_SET` (0, from the start, the default), `os.SEEK_CUR` (1, from here), `os.SEEK_END` (2, from the end). Seeking lets you jump straight to the bytes you want instead of reading everything before them.

**Worked example.** Read the last 16 bytes of a file without reading the rest — seek to 16 bytes *before* the end:

```python
import os
with open("big.bin", "rb") as f:
    f.seek(-16, os.SEEK_END)   # cursor now 16 bytes from EOF
    f.tell()                    # e.g. 1000 on a 1016-byte file
    tail = f.read()             # just those last 16 bytes
```

That's the seed of a real `tail`: to show the last few lines of a huge file, seek near the end and read *backwards* in blocks until you've found enough newlines — never touching the front of the file. (Seeking by *character* only makes sense in binary mode; text-mode offsets are opaque cookies from `tell`, not byte counts, because decoding is in the way.) The `ftail` kata below uses a simpler constant-memory trick, but `seek` is why real `tail` is instant even on a terabyte.

## Exercises

**E3.1 — Why is one O(1) and the other O(file)? (reader-solved).** Explain, in terms of *what objects exist in memory and when*, why `for line in f` uses constant memory but `f.readlines()` doesn't. <details><summary>Answer</summary>A file object is an **iterator**: each step it reads just enough of the underlying byte stream (buffered ~8 KB at a time) to produce the next line, yields that one line, and on the next loop iteration the previous line has no remaining reference and is garbage-collected. At any instant exactly one line (plus the small read buffer) is alive — so peak memory is set by the *longest single line*, not the file. `f.readlines()`, by contrast, is eager: it loops internally to the end and appends **every** line to a `list`, which it returns. The whole file's worth of line strings, plus the list's own overhead, are all resident at once — peak memory is the file size. Same lines produced; the difference is whether they *coexist*. That's O(1) vs O(file), and it's why the first survives a 10 GB log and the second OOM-kills the process.</details>

**E3.2 — Make a big-ish file and feel the difference (hands-on).** In a real terminal, create a million-line file and compare the two strategies' memory:

```bash
python3 -c "from pathlib import Path; Path('big.txt').write_text(''.join(f'line {i}\n' for i in range(1_000_000)))"
/usr/bin/time -l python3 -c "print(sum(1 for _ in open('big.txt')))"        2>&1 | grep -i "maximum resident"   # iterate
/usr/bin/time -l python3 -c "print(len(open('big.txt').readlines()))"       2>&1 | grep -i "maximum resident"   # slurp
```

(On Linux use `/usr/bin/time -v` and look at "Maximum resident set size".) The slurp's peak RSS will be many times the iterate's — you've now *measured* O(file) vs O(1). Then explore this repo with `pathlib`: `python3 -c "from pathlib import Path; print(sorted(p.name for p in Path('.').glob('*.md')))"` from the chapter directory lists every phase file — no `os.listdir` + string filtering in sight.

**Practice:** now do the katas [`practice/k3a-fhead`](practice/k3a-fhead/) (preview the top of a huge log lazily — `enumerate` + `break`) and [`practice/k3b-ftail`](practice/k3b-ftail/) (the *last* N lines in constant memory — `deque(maxlen=n)`), then the challenge [`practice/c3-chunkcopy`](practice/c3-chunkcopy/) (copy a multi-gigabyte binary file through a fixed-size window). Finish Part A with the project [`practice/p03-linetool`](practice/p03-linetool/) — a head/tail peek tool that combines all of Part A: lazy reads (phase 3), correct encoding (phase 2), and the out/err/exit-code stream contract (phase 1). See the PRACTICE MAP in the [roadmap](roadmap.md).

> **Gate 3** — all `practice/k3*`, `practice/c3*`, and the `p03-linetool` judge green + self-checks ticked before Phase 4. You should be able to state, without notes, why `for line in f` is O(1) memory while `.read()` is O(file), and reach for `Path` operators instead of `os.path` string-munging by reflex. **This closes Part A** — your program can now talk to streams and files at any scale.

**Next:** [`04-argv.md`](04-argv.md) — Part B opens: your tool has an engine, now it needs a steering wheel. We start with raw `sys.argv` and the Unix argument/exit-code contract before reaching for `argparse`.
