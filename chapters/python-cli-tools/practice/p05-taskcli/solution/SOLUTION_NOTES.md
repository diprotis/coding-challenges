# p05-taskcli — solution notes

## Architecture: three layers, cleanly split

- **Storage** (`_load` / `_save` / `_next_id`) — pure file I/O over JSON Lines. This is
  the Part A muscle: read text with an explicit `encoding`, parse per line, write it back.
- **CLI** (`build_parser`) — declares the whole interface in one place. Separating it into
  its own function is what lets milestone 1 test the parser in isolation, and it's good
  hygiene regardless.
- **Dispatch** (`main`) — parse, load, branch on `args.cmd`, mutate, save. `main` is the
  only thing that talks to both layers.

## Why `main(argv=None)` is shaped that way

```python
def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    ...
```

Two callers, one function. **Tests** pass an explicit list (`main(["--store", ..., "list"])`)
so they're deterministic and never touch the real `sys.argv`. The **installed command**
calls `main()` with no arguments, so it falls back to `sys.argv[1:]`. This is the exact
signature Part C wires to a console script (`taskcli = "taskcli:main"`), and returning an
`int` means the script's exit code is whatever `main` returns — the phase-4 contract,
packaged.

## Why the `--store` option is global (and goes first)

`--store` is added to the **top-level** parser before `add_subparsers`, so the invocation
is `taskcli --store x.jsonl add "..."`. argparse consumes the global option, then hands the
remaining tokens (`add "..."`) to the subparser. Put a global option *after* the verb and
argparse errors with "unrecognized arguments" — the subparser doesn't know about it. The
default chains `TASKCLI_STORE` env var → `tasks.jsonl`, which is why the judge can drive
persistence either via `--store tmp_path` or by monkeypatching the env var.

## JSON Lines, and why persistence is real here

Each `main()` call `_load`s from disk, mutates, and `_save`s — nothing is kept in memory
between invocations. That's what makes `add` in one call and `list` in the next actually
work, and it's what the round-trip milestone verifies: the tasks live on disk as one JSON
object per line. JSON Lines (rather than one big JSON array) is the pragmatic choice for
append-oriented records — it's what tools like `jq`, log pipelines, and `ndjson` consumers
expect, and appending a task never has to rewrite the whole file's bracket structure.

## The two-tier exit-code contract

- **Usage errors → exit 2, automatically.** No subcommand (`required=True`), unknown verb,
  `--priority urgent` (rejected by `choices=`), `done abc` (rejected by `type=int`). argparse
  prints usage to stderr and raises `SystemExit(2)`. Zero code from us.
- **Runtime errors → exit 1, by hand.** `done 99` / `rm 99` when that id isn't present:
  well-formed command, impossible request. We print to stderr and `return 1`. We do *not*
  call `parser.error()` (that's exit-2 territory).

That split is exactly what lets someone script it: `taskcli done 5 && notify "closed #5"`.

## Where this goes next

Part C's `p08-packagetaskcli` takes this file unchanged, drops it into a `src/` layout with
a `pyproject.toml`, and exposes `taskcli:main` as an installed console script — so the same
`main()` you tested here becomes a command on your PATH. Build it clean now; you ship it
later.
