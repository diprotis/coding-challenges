# capstone — `peek`

**Difficulty:** Capstone (Stretch) · **Concepts:** the whole chapter — streams & exit codes (Part A), files at scale (Part A), `argparse` (Part B), an entry point (Part C), shipping as an executable (Part D) · **Phase:** [09 — Shipping executables](../../09-executables.md)

## The scenario

You keep landing in a directory full of mystery files — a log, a `.bin` someone
dropped, a CSV, a maybe-truncated download — and you want a **fast first look**
without opening each in an editor or risking `cat`-ing a binary and scrambling your
terminal. So you build `peek`: a small utility you'd actually keep on your PATH that,
for any file, tells you **how big it is, whether it's text or binary, and shows you
the first few lines (or a hex preview if it's binary).** Think of it as the sniff
test you run before deciding what to do with a file.

`peek` is the chapter's capstone because it needs **every Part at once**: it reads
files and stdin safely and *at scale* (Part A), parses a real flag interface with
the right exit codes (Part B), is structured as an installable package with an
entry point (Part C), and is designed to **ship** as an executable (Part D).

> It is **not** `wc`. `peek` previews and classifies a file; it never counts its
> words/lines/bytes as its purpose. (It reports a size, the way `ls -l` does — but
> that's `stat`, not the counting that is your challenge-01 work.)

## The spec

```
peek [OPTIONS] [FILE]
```

- **With no FILE**, read **stdin**.
- **Default output** is a short report: one header line, then a preview.
  - Header: `<name>: <size> bytes, <kind>` where `kind` is `text` or `binary`.
    For a real file, `<name>` is the filename and `<size>` is its true size on
    disk; for stdin, `<name>` is `<stdin>`.
  - **Kind detection:** binary if the sample contains a **NUL byte** (`\x00`) or
    fails to decode as UTF-8; otherwise text.
  - **Preview:** if text, the first few **lines**; if binary, a **hex preview** of
    the first bytes (offset + hex + printable-ASCII columns, like `xxd`).
- **`-n / --lines N`** — how many head lines (text) or rows of 16 bytes (hex) to
  show. Default small (5).
- **`--hex`** — force a hex preview even for a text file. (The header still reports
  the true `kind`; only the preview changes.)
- **Read large files without slurping them** — inspect a file far bigger than RAM
  by reading only a **capped sample**, not the whole thing. The reported size is
  still the file's true size (a cheap `stat`), but you never read gigabytes to show
  5 lines.
- **Exit codes / streams (the Part B contract):**
  - success → report on **stdout**, exit **0**.
  - missing or unreadable FILE → a diagnostic on **stderr**, exit **1**, nothing on
    stdout.
  - bad usage (e.g. `-n notanumber`) → exit **2** (let `argparse` do this).
  - `-h/--help` → help on stdout, exit **0**.

## Required entry points

Split the logic from the plumbing so the logic is testable without a terminal:

```python
def inspect(path_or_stream, lines: int = 5, force_hex: bool = False) -> str:
    """Return the report string for a file path OR an already-open stream."""

def main(argv: list[str] | None = None) -> int:
    """Parse argv, print the report, return an exit code. argv defaults to sys.argv[1:]."""
```

`main` is the **console-script target**: the package's `pyproject.toml` would
declare `peek = "peek.cli:main"`. `inspect` is the pure core the acceptance suite
drives directly with `tmp_path` files and `io.StringIO`/`io.BytesIO` streams.

## Milestones (build it in this order)

1. **The core, on text.** Write `inspect` for a text file path: `stat` the size,
   read a capped sample, decode UTF-8, return the header + the first `lines` lines.
   Get `test_text_report_has_size_and_head` and `test_lines_limits_text_output`
   green.
2. **Binary + hex.** Add kind detection (NUL byte or non-UTF-8 → binary) and a
   `hex_preview` (offset / hex / ASCII rows). Wire `--hex` to force it on text.
   Green: the binary, `--hex`, and non-ASCII tests.
3. **The CLI.** Write `build_parser()` (positional `file` with `nargs="?"`,
   `-n/--lines` as `type=int`, `--hex` as a flag) and `main(argv)`: dispatch to
   stdin when no FILE, catch `OSError` → stderr + return 1, else print + return 0.
   Green: the `main_*` tests, including missing-file, stdin, `-h`, and bad-usage.
4. **Ship it (offline milestone).** You can't unit-test packaging, so *do it by
   hand once* and record it: install it with `uv tool install .`, build a
   `peek.pyz`, and run `python -m peek`. The exact commands are in
   `solution/SOLUTION_NOTES.md` — reproduce them and see your tool run three ways.

## One end-to-end example

```console
$ printf 'first\nsecond\nthird\nfourth\n' > demo.txt
$ python peek.py -n 2 demo.txt
demo.txt: 26 bytes, text
first
second
$ python peek.py --hex -n 1 demo.txt
demo.txt: 26 bytes, text
00000000  66 69 72 73 74 0a 73 65 63 6f 6e 64 0a 74 68 69  first.second.thi
$ python peek.py nope.txt; echo "exit=$?"
peek: nope.txt: No such file or directory
exit=1
```

## Acceptance (`test_peek.py`)

- text file → report shows size + head lines; `-n 2` limits to 2 lines
- binary file (NUL bytes) → header says `binary`, body is a hex preview
- `--hex` on a text file → header still `text`, body is hex
- non-ASCII text (`café`) → classified `text`, not binary
- `inspect` also accepts an open stream (`StringIO`/`BytesIO`)
- `main`: text file → stdout + exit 0; missing file → stderr + exit 1, empty stdout
- `main`: no FILE reads stdin; `-h` exits 0; `-n notanumber` exits 2
- a 5000-line file with `-n 3` returns exactly 3 lines (laziness proxy)

## Constraints

- Standard library only.
- Don't slurp the whole file to preview it — read a capped sample.
- `main` **returns** the exit code; the `if __name__` guard turns it into
  `SystemExit`. Don't call `sys.exit()` inside `inspect`.

<details><summary>Hint (only if stuck on kind detection)</summary>

For the text/binary guess: `b"\x00" in sample` catches most binaries immediately.
For the rest, try to UTF-8-decode the sample — but a *text* file whose sample
boundary chops a multi-byte character (a half-written `é`) would wrongly raise.
The robust trick is `codecs.getincrementaldecoder("utf-8")().decode(sample,
final=False)`: with `final=False` it buffers a partial trailing character instead
of erroring, so only genuinely non-UTF-8 bytes raise `UnicodeDecodeError`.
</details>

## Run the judge

```bash
python3 -m pytest capstone-peek
```
