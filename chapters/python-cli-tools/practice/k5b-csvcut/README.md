# k5b — `csvcut`: extract columns, comma-aware

**Difficulty:** Medium · **Tags:** `argparse`, `type=` validator, `nargs="?"`, stdin, the
`csv` module · **Phase:** [`05-argparse.md`](../../05-argparse.md)

## The scenario

Ops hands you an export: `contacts.csv`, and all anyone actually wants is the name and
the city — columns 1 and 3. `cut -f 1,3` won't do, because `cut` splits on a delimiter
blindly and one of your rows is `Ada,"Lovelace, Ada",London` — the quoted note contains a
comma. Split naively and every row after that one is misaligned. You need a column
cutter that understands CSV quoting. That's `csvcut`.

## The tool

`csvcut` is `cut -f`, but it parses with Python's `csv` module so quoted commas stay
inside their field. It reads from a FILE or from stdin, selects 1-based columns, and
writes them back out as CSV.

## Signature

```python
def csvcut(argv: list[str], stdin, stdout) -> int:
    """Parse ARGV, read CSV from FILE (or `stdin`), write selected columns to
    `stdout` as CSV. Return 0 on success. May raise SystemExit via argparse."""
```

- `-f` / `--fields` — **required** option, a comma-separated list of **1-based** column
  numbers, e.g. `-f 1,3`. Use a `type=` function that turns `"1,3"` into `[1, 3]` and
  raises `argparse.ArgumentTypeError` on anything that isn't a comma list of positive
  ints (so bad input becomes an automatic exit-2).
- `FILE` — **optional positional** (`nargs="?"`). If given, read that file; if omitted,
  read from the `stdin` stream passed in.
- Writes the selected columns of every row, in the order requested, as CSV to `stdout`.
- Returns `0`.

## Examples

Given this CSV (note the quoted comma in row 2):

```
name,note,city
Ada,"Lovelace, Ada",London
Alan,Turing,Bletchley
```

`csvcut(["-f", "1,3"], stdin=<that text>, stdout)` writes:

```
name,city
Ada,London
Alan,Bletchley
```

`csvcut(["-f", "3,1"], ...)` reorders — columns come out in the order you asked:

```
city,name
London,Ada
Bletchley,Alan
```

Free from argparse (the judge checks these):

| `argv` | what happens |
|--------|--------------|
| `["-f", "abc"]` | `--fields` validator rejects it → usage error on stderr, `SystemExit` code **2** |
| `[]` (no `-f`) | required option missing → `SystemExit` code **2** |
| `["-f", "9"]` (only 3 columns) | field out of range → `parser.error(...)` → `SystemExit` code **2** |

## Constraints

- Use the `csv` module for **both** reading and writing. Do **not** `line.split(",")` —
  that's the whole point.
- Columns are 1-based on the command line (matching `cut`); the leftmost column is `1`.
- A requested column that doesn't exist in a row is a usage error: call
  `parser.error("...")` (which exits 2) rather than letting an `IndexError` escape.
- `FILE` is optional; when absent, read from the `stdin` argument (not the real
  `sys.stdin`, so the judge can feed it an `io.StringIO`).
- Standard library only.

## Hints

<details><summary>Hint 1 — a custom type= is just a function</summary>

`type=` accepts any callable `str -> value`. Write `def fields(s): return [int(x) for x in
s.split(",")]` and pass `type=fields`. If it raises `argparse.ArgumentTypeError("...")`,
argparse turns that into the standard usage error + exit 2 — you don't call `sys.exit`.
</details>

<details><summary>Hint 2 — optional FILE, else the stream</summary>

`parser.add_argument("file", nargs="?")` makes `args.file` either a path string or
`None`. Then `src = open(args.file, newline="") if args.file else stdin`. Pass
`newline=""` to `open` when using the `csv` module — that's the documented way to avoid
double-translated newlines.
</details>

<details><summary>Hint 3 — 1-based to 0-based, and clean output</summary>

`csv.reader(src)` yields each row as a list of strings. For a requested 1-based field
`f`, the value is `row[f - 1]`. Build `[row[f-1] for f in args.fields]` and hand it to
`csv.writer(stdout, lineterminator="\n").writerow(...)`. Set `lineterminator="\n"` or the
default `\r\n` sneaks into your output.
</details>

## Run the judge

```bash
python3 -m pytest k5b-csvcut
```
