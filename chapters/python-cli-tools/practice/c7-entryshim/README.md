# c7 — `entryshim`

**Difficulty:** Hard (challenge) · **Concepts:** entry-point resolution + invocation, exit codes, `sys.exit`/`SystemExit`, `sys.path` · **Phase:** [07 — Entry points & `python -m`](../../07-entry-points.md)

## The situation

When you `pip install` or `uv sync` a project, the build backend writes a little executable
into the environment's `bin/` for every `[project.scripts]` entry — for this repo,
`ccwc = "ccwc.cli:main"` becomes a real file `.venv/bin/ccwc` whose body is essentially
`from ccwc.cli import main; sys.exit(main())`. You've read that generated shim. Now build
the thing that *generates and runs* it.

Write `run_entry`: a pure-Python reproduction of what the terminal does when you type an
installed command. Given an entry-point spec (`"module:attr"`), an argument list, and a
pair of output streams, it should **resolve** the spec to a callable and then **invoke**
it exactly as a console-script wrapper would — handing the callable the argv and streams,
and turning whatever happens into the single integer a shell would see in `$?`.

The tools you point it at are ordinary Python functions with the shape
`func(argv, out, err) -> int | None`: they read their arguments, may write to the streams
they're handed, and return an exit code (or nothing). Your shim doesn't care what they do —
it cares about running them and reporting the right status.

## Required entry point

```python
def run_entry(spec: str, argv: list[str], stdout, stderr) -> int:
    """Resolve `spec` (module:attr), call it as callable(argv, stdout, stderr),
    and return the exit code the terminal would see."""
```

Behaviour:

- Resolve `spec` the way a console script does (import the module left of `:`, walk the
  dotted attribute right of `:`), then call the resolved object as
  `callable(argv, stdout, stderr)`.
- The callable's **`int` return** is the exit code. If it returns **`None`**, the exit
  code is **`0`** (a function that just "did its job" succeeded).
- If the spec can't be resolved — no `:`, missing module, missing attribute — write an
  error line to `stderr` and return **`1`**. Don't let the resolution failure crash your
  shim; a real launcher reports it and exits non-zero.

## One end-to-end example

```python
import io
# Suppose sys.path has a module `greeter` with:
#     def main(argv, out, err):
#         out.write("hello " + " ".join(argv) + "\n")
#         return 0

out, err = io.StringIO(), io.StringIO()
code = run_entry("greeter:main", ["ada", "grace"], out, err)

assert code == 0
assert out.getvalue() == "hello ada grace\n"
assert err.getvalue() == ""
```

## Constraints

- Standard library only. Deterministic, offline. The judge puts its own temporary helper
  module on `sys.path` and points `spec` at it — so `run_entry` must resolve by import, not
  by file path.
- `stdout`/`stderr` are writable text file objects (real files, `sys.stdout`, or
  `io.StringIO` in the judge). Write to the ones you're handed; don't touch the process's
  real streams.
- Think about every way the callable can *finish*, not just a clean `return`. The terminal
  turns each of them into one number.

<details><summary>Hint (one only)</summary>

Resolution is the k7a `resolve_entry` you already built — reuse that shape (partition on
`:`, `importlib.import_module`, loop `getattr`). The interesting half is *invocation*: a
callable can hand you back a value, hand you back nothing, or stop the program on its own.
A shim has to normalise all of those into one integer.
</details>

## Run the judge

```bash
python3 -m pytest c7-entryshim
```
