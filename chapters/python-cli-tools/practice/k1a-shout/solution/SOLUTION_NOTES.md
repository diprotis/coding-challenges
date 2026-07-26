# Notes — `shout`

## The idiom

```python
return text.upper()
```

One method call. `str.upper()` returns a **new** string (Python strings are
immutable) where every cased character is replaced by its upper-case form, per the
Unicode character database. That's why:

- `"café".upper() == "CAFÉ"` — the `é` is uppercased because case-mapping is a
  Unicode operation, not an ASCII one. You did not have to encode to bytes or think
  about the encoding at all; that's a Phase 2 concern.
- `"a\nb\n".upper() == "A\nB\n"` — `\n` is not a cased character, so it's copied
  verbatim. A filter that dropped or added a newline would corrupt the stream.
- `"Log42: ok!".upper() == "LOG42: OK!"` — digits and punctuation have no upper
  form and pass straight through.

## Why not loop?

You *could* write `"".join(chr(...) for c in text)`, but you'd be reimplementing
Unicode case-folding by hand and would get it wrong for accented and non-Latin text.
Reach for the batteries: the string already knows how to case itself.

## How it maps to a real tool

This is the pure core of a Unix **filter**. The CLI wrapper is tiny:

```python
import sys
sys.stdout.write(shout(sys.stdin.read()))
```

That's the shape of `tr '[:lower:]' '[:upper:]'`: read stdin, transform, write
stdout, touch neither stderr nor the exit code on the happy path. Keeping the
transform as a pure `str -> str` function is what lets a judge (or a unit test) grade
it with no terminal, no pipes, and no files — you feed it a string and check the
string that comes back.
