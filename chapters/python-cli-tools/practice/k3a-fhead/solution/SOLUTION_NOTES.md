# `fhead` — solution notes

## The idiom

```python
for i, line in enumerate(f):
    if i >= n:
        break
    out.append(line.rstrip("\n"))
```

Three moving parts:

1. **`for line in f`** — a file object *is* an iterator over its lines. Each pass reads
   just far enough into the file to yield the next line, keeping the reader's buffer
   (~8 KB) as the only working set. It never materialises the rest of the file.
2. **`enumerate` + `break`** — the early `break` is the laziness. Once you have `n`
   lines you stop, so on a 41 GB file you read a few hundred bytes and return. Contrast
   `f.readlines()[:n]`, which reads all 41 GB into a list *first* and then throws almost
   all of it away.
3. **`line.rstrip("\n")`** — `str.rstrip(chars)` strips only the characters you pass, so
   trailing spaces and tabs survive; only the line terminator goes. The last line of a
   file with no final newline has nothing to strip and comes back unchanged.

Guarding `n <= 0` up front means we don't even open the file for a no-op.

## Why it maps to the real tool

This is exactly how GNU/BSD `head` behaves: `head -n 10 huge.log` returns instantly
because it reads sequentially and stops at line 10. The reason `head` (and this `fhead`)
can be pointed at a file bigger than RAM is the same reason `for line in f` is O(1) in
memory — see the memory-vs-size figure in Phase 3. Slurping is O(file); lazy iteration is
O(one line).

## Note on testing laziness

A unit test can't easily *prove* we stopped early — reading all lines and slicing would
return the same list. The judge checks the observable contract (right lines, no
newlines, edge cases). The laziness lives in the `break`; a `.readlines()[:n]`
implementation would pass the judge but fail the real 41 GB log, which is the whole point
of writing it the lazy way even when the test can't see the difference.
