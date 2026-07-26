# p05 — `taskcli`: a complete task tracker (Part B project)

**Combines:** everything in Part B (argparse subcommands, options, flags, exit codes) with
Part A (file storage, streams). **Phases:** [`04-argv.md`](../../04-argv.md),
[`05-argparse.md`](../../05-argparse.md).

This is the project that closes Part B — and the tool you'll **package** in Part C's
project (`p08-packagetaskcli`) and point a console-script at. So build it cleanly: a real
`main()` entry point, tasks that persist to disk, four subcommands, and exit codes a shell
can trust.

## The scenario

You want a task tracker you actually use from the terminal:

```console
$ taskcli add "ship the release" --priority high
added #1: ship the release
$ taskcli add "reply to Dana"
added #2: reply to Dana
$ taskcli list
[ ] 1 (high) ship the release
[ ] 2 (med) reply to Dana
$ taskcli done 1
$ taskcli list
[ ] 2 (med) reply to Dana
$ taskcli list --all
[x] 1 (high) ship the release
[ ] 2 (med) reply to Dana
$ taskcli rm 2
$ echo $?
0
```

It's `notectl` (k5c) grown up: JSON storage, priorities, an `--all` filter, a `rm` verb,
and a proper packaged entry point.

## Required entry point

```python
def main(argv: list[str] | None = None) -> int:
    """The real entry point. If argv is None, use sys.argv[1:]. Return an exit
    code: 0 success, 2 usage error (via argparse SystemExit), 1 runtime error."""

def build_parser() -> argparse.ArgumentParser:
    """Return the fully-wired parser (so milestone 1 can be tested in isolation)."""
```

`main()` is the contract Part C depends on — a console script will resolve to
`taskcli:main`. It must accept an optional `argv` (defaulting to `sys.argv[1:]`) so tests
can call `main(["--store", str(tmp), "list"])` directly.

## The interface

A **global** `--store PATH` option selects the store file. It comes *before* the
subcommand (`taskcli --store x.jsonl add "..."`), defaults to the `TASKCLI_STORE`
environment variable, and falls back to `tasks.jsonl`. Tests inject a `tmp_path` file
through `--store`.

| Subcommand | Arguments | Does | Exit |
|------------|-----------|------|------|
| `add TEXT` | `--priority {low,med,high}` (default `med`) | append a task; print `added #ID: TEXT` | 0 |
| `list` | `--all` | print open tasks (or all with `--all`), one per line | 0 |
| `done ID` | — | mark task ID done | 0, or **1** if no such ID |
| `rm ID` | — | delete task ID | 0, or **1** if no such ID |

**List format** (one line per task): `"{box} {id} ({priority}) {text}"` where `box` is
`[ ]` for open and `[x]` for done. Plain `list` shows only open tasks; `list --all` shows
open and done.

## Storage

Tasks persist as **JSON Lines** — one JSON object per line — in the store file. Each task
has at least: an integer `id` (monotonic, 1-based; the next id is `max(existing)+1`), the
`text`, a boolean `done`, and a `priority`. A missing store file means "no tasks yet".

## Milestones

Build and verify in this order (each maps to tests in `test_taskcli.py`):

1. **Parser** — `build_parser()` wires the global `--store`, the four subcommands, and
   their args; `taskcli -h` and `taskcli add -h` print help and exit 0; no subcommand
   exits 2.
2. **Round-trip** — `add` then `list` shows the task; the store file on disk contains it
   as JSON Lines and survives a fresh `main()` call (persistence, not in-memory state).
3. **Mutation** — `done ID` flips a task's `done`; `rm ID` removes it; `list` vs
   `list --all` filter correctly.
4. **Exit codes** — `0` on success; `2` for usage errors (no subcommand, unknown verb,
   `done abc`, bad `--priority`); `1` for a runtime error (`done`/`rm` on an id that isn't
   there), with the message on stderr.

## Acceptance

```bash
python3 -m pytest p05-taskcli
```

All of `test_taskcli.py` green. That suite drives `main()` with `tmp_path` stores and
`capsys`, exercising all four milestones — including the exit-code contract.

## Hints

<details><summary>Hint 1 — global option before subparsers</summary>

Add `--store` to the **top-level** parser *before* calling `add_subparsers`, so it's
parsed ahead of the verb: `taskcli --store x add "..."`. (A global option placed after the
subcommand won't be recognised — argparse hands everything after the verb to the
subparser.)
</details>

<details><summary>Hint 2 — JSON Lines round-trip</summary>

Write with `"".join(json.dumps(t) + "\n" for t in tasks)`; read with
`[json.loads(line) for line in text.splitlines() if line.strip()]`. Each `main()` call
loads from disk, mutates, and saves — that's what makes persistence real rather than
in-memory.
</details>

<details><summary>Hint 3 — separate the two failure classes</summary>

Let argparse own usage errors (missing subcommand, bad `--priority` via `choices=`, non-int
`ID` via `type=int`) → exit 2, for free. Handle "id not found" yourself: print to stderr,
`return 1`. Don't use `parser.error()` for the not-found case — that would report exit 2.
</details>
