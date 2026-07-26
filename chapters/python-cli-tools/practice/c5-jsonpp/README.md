# c5 — `jsonpp`: a JSON reformatter (a mini `jq .`)

**Difficulty:** Hard (challenge) · **Tags:** `argparse`, `json`, stdin/file, exit codes,
mutually-exclusive options · **Phase:** [`05-argparse.md`](../../05-argparse.md)

## The situation

A webhook you're debugging spits out JSON as one dense, unreadable line. You want a filter
you can pipe it through — `curl ... | jsonpp` — that reads JSON from **stdin or a file**
and prints it back **pretty-printed**, with an indent you can dial, or **compacted** to
the smallest form when you're about to paste it somewhere size-sensitive. It's the
`.`-filter of `jq`, minus the query language: reformat, don't transform.

Three things make it a real tool rather than a one-liner, and they're the three you have
to get right:

1. **Where the data comes from.** A positional `FILE` if given; otherwise read stdin.
2. **How it's formatted.** `--indent N` sets the pretty-print indent (default a sensible
   2). `--compact` strips all optional whitespace. These two are *alternatives* — asking
   for both at once is a usage error.
3. **What happens when things go wrong.** Malformed JSON is a *runtime* failure (the input
   was bad, not your command line); a contradictory command line is a *usage* failure. The
   exit codes must tell those apart — that's the phase-4 contract.

## Required entry point

```python
def jsonpp(argv: list[str], stdin, stdout, stderr) -> int:
    """Read JSON from FILE (or `stdin`), write reformatted JSON to `stdout`.

    Returns 0 on success; 1 if the input is not valid JSON (message to
    `stderr`); 2 (via SystemExit) on a bad command line. The streams are passed
    in so the harness can drive it with io.StringIO."""
```

- Write the reformatted JSON to `stdout` followed by a single trailing newline.
- `--indent N` → `json.dumps(obj, indent=N)`; default indent is **2**.
- `--compact` → the tightest form (no spaces after `,` or `:`).
- Invalid JSON → print an error to `stderr`, return **1**. Do not raise.
- Return `0` on success.

## One end-to-end example

```text
echo '{"b":1,"a":[1,2]}' | jsonpp
```
prints (indent 2, keys in their original order):
```json
{
  "b": 1,
  "a": [
    1,
    2
  ]
}
```
and exits `0`. With `--compact` the same input yields `{"b":1,"a":[1,2]}` and a newline.

## Constraints

- Use `argparse` and the `json` module. Standard library only.
- The three streams are parameters — read/write those, not the real `sys.*`, so the judge
  can feed `io.StringIO`.
- Reading a `FILE` that doesn't exist should be reported like invalid input (stderr,
  return 1), not crash with a traceback.

<details><summary>Hint (only if you're stuck on the formatting knobs)</summary>

`json.dumps` does all the formatting: `indent=N` for pretty, `separators=(",", ":")` for
compact. Read the whole input, `json.loads` it inside a `try`, and catch
`json.JSONDecodeError`. Think carefully about how you make `--indent` and `--compact`
mutually exclusive — and test what happens when the value passed happens to equal the
default.
</details>

## Run the judge

```bash
python3 -m pytest c5-jsonpp
```
