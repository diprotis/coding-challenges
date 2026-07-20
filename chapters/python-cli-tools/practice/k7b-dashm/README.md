# k7b — `dashm`

**Difficulty:** Easy · **Concepts:** the `__main__.py` convention, `python -m package`, `raise SystemExit(main())` · **Phase:** [07 — Entry points & `python -m`](../../07-entry-points.md)

## The scenario

Your teammate cloned the project but hasn't installed it yet, so the `ccwc` console script
isn't on their `PATH` — and they're stuck. You want them to be able to run the tool the
zero-install way: `python -m yourpkg`. To make a package runnable like that, you add one
tiny file, `__main__.py`, whose whole job is to import the entry function and run it as the
process exit code. You're building the little author that emits that file's source, so it's
always the same correct two lines instead of something you retype (and typo) each project.

## The tool

This mirrors the `__main__.py` that packaging tutorials tell you to "just add." When you
run `python -m ccwc`, Python looks inside the `ccwc` package for `__main__.py` and executes
it — the package-level equivalent of `if __name__ == "__main__":`. The standard body imports
`main` from the sibling `cli` module and runs it with `raise SystemExit(...)` so `main`'s
return value becomes the exit code.

## Signature

```python
def dunder_main_source(entry_func: str = "main") -> str:
    """Return the source text for a package's __main__.py that runs `entry_func`."""
```

## Examples

```python
# default entry function is `main`:
src = dunder_main_source()
assert src == "from .cli import main\n\nraise SystemExit(main())\n"

# parameterised for a differently named entry function:
src = dunder_main_source("run")
assert "from .cli import run" in src
assert "raise SystemExit(run())" in src

# whatever it returns must be valid Python (it's going into a real file):
compile(dunder_main_source(), "<generated>", "exec")   # must not raise
```

## Constraints

- Import from the **sibling `cli` module** with a relative import: `from .cli import <name>`.
  (The leading dot means "the `cli` next to me in this package.")
- Run it as the exit code with **`raise SystemExit(<name>())`**, not a bare `<name>()` —
  that's what forwards the return value to the shell as the process status.
- The returned string must be **valid Python** (`compile(src, "<m>", "exec")` must not
  raise) and end with a trailing newline (files end in a newline).
- `entry_func` defaults to `"main"`. Standard library only.

## Hints

<details><summary>Hint 1 — this is string construction, not code execution</summary>

You are *returning source text*, not running it. An f-string with `entry_func` dropped
into both the import line and the `SystemExit(...)` call is the whole function body. Match
the exact newlines shown in the example (a blank line between the two statements, trailing
newline at the end).
</details>

<details><summary>Hint 2 — why <code>raise SystemExit(main())</code>?</summary>

`raise SystemExit(x)` is the same mechanism as `sys.exit(x)`: if `x` is an int it becomes
the exit status; if it's `None` the status is `0`. Using it (rather than a bare `main()`
call) is what makes a `main()` that `return`s an int actually set the shell's `$?`.
</details>

## Run the judge

```bash
python3 -m pytest k7b-dashm
```
