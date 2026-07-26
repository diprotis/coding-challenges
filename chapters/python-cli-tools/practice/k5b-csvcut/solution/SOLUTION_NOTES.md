# k5b-csvcut — solution notes

## The idiom

Two argparse features carry this tool: a **custom `type=` converter** and an **optional
positional**.

```python
def _field_list(spec: str) -> list[int]:
    try:
        fields = [int(p) for p in spec.split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError(f"... got {spec!r}")
    if any(f < 1 for f in fields):
        raise argparse.ArgumentTypeError("columns are 1-based (>= 1)")
    return fields

parser.add_argument("-f", "--fields", type=_field_list, required=True)
parser.add_argument("file", nargs="?")
```

`type=` is any callable `str -> value`. argparse runs it on the raw string and stores the
**result** — so by the time you touch `args.fields` it's already a `list[int]`, validated.
When the converter raises `argparse.ArgumentTypeError`, argparse catches it and turns it
into the standard `usage: ... error: ...` message on stderr plus `sys.exit(2)`. You never
write the error path.

`nargs="?"` makes `file` optional: `args.file` is the path or `None`. `None` means "read
the stream we were handed" — the classic filter fallback to stdin.

## Why the `csv` module, not `split(",")`

The row `Ada,"Lovelace, Ada",London` has **three** fields, not four. The comma inside the
quotes belongs to field 2. `line.split(",")` gives you four pieces and every subsequent
column is off by one. `csv.reader` implements the actual CSV grammar (quoting, escaping,
embedded newlines) so `row` is `['Ada', 'Lovelace, Ada', 'London']`. Symmetrically,
`csv.writer` **re-quotes** any field that would otherwise be ambiguous — that's why
`"Lovelace, Ada"` comes back out with its quotes. Set `lineterminator="\n"`; the writer
defaults to `\r\n` (the RFC 4180 line ending), which you rarely want in a Unix pipe.

Two more real-world details: pass `newline=""` to `open()` when feeding the `csv` module
(the docs require it so the module can handle embedded newlines itself), and treat a
column index past the end of a row as a *usage* error via `parser.error()` — same exit-2
contract as a bad flag.

## The real tool it mirrors

This is `cut -f`, or the `csvcut` from the [csvkit](https://csvkit.readthedocs.io/)
toolkit, or a one-line `awk -F,` — except quote-safe. The lesson generalises: whenever a
CLI takes "structured text," reach for the module that knows the format (`csv`, `json`,
`configparser`) instead of splitting on a delimiter and hoping.
