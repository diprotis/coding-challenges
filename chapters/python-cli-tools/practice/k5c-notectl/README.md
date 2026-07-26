# k5c — `notectl`: subcommands (the `git`/`docker` pattern)

**Difficulty:** Hard · **Tags:** `argparse`, `add_subparsers`, dispatch, file storage, exit
codes · **Phase:** [`05-argparse.md`](../../05-argparse.md)

## The scenario

You keep a running scratch list during the day — "call bob", "review PR #42" — and you
want to jot and tick them from the terminal without opening an app. One program, three
verbs: `notectl add "..."`, `notectl list`, `notectl done 2`. This is exactly how `git`
(`git add`, `git commit`), `docker` (`docker run`, `docker ps`), and `uv` (`uv add`,
`uv sync`) are shaped: a single command that **dispatches** to a subcommand, each with its
own arguments. You'll build that structure with `argparse` subparsers.

## The tool

`notectl` is a minimal note manager backed by a plain text file — one note per line. It's
the smallest thing that exercises the whole subcommand mechanism, and you'll meet the same
shape again in the Part B project (`p05-taskcli`) and again when this tool gets packaged in
Part C.

## Signature

```python
def notectl(argv: list[str], store_path: str) -> int:
    """Parse ARGV, act on the note file at `store_path`, return an exit code.

    `store_path` is injected so the judge can point it at a tmp_path file.
    May raise SystemExit via argparse (e.g. no subcommand -> code 2)."""
```

Three subcommands (register them with `parser.add_subparsers(dest="cmd",
required=True)`):

- **`add TEXT`** — append `TEXT` as a new note line to the store. Return `0`.
- **`list`** — print every note to **stdout**, numbered from 1, as `"{n}. {note}"`.
  Return `0`. (Empty store → prints nothing, still `0`.)
- **`done N`** — mark note number `N` (1-based) done by prefixing it with `"[x] "`.
  Return `0`. If `N` is out of range, print an error to **stderr** and return `1`
  (a *runtime* error, not a *usage* error).

## Examples

```text
notectl(["add", "buy milk"], store)     -> 0     # store now: "buy milk"
notectl(["add", "call bob"], store)     -> 0     # store now: "buy milk\ncall bob"

notectl(["list"], store)                -> 0
  # prints:
  #   1. buy milk
  #   2. call bob

notectl(["done", "1"], store)           -> 0     # store: "[x] buy milk\ncall bob"
notectl(["list"], store)                -> 0
  # prints:
  #   1. [x] buy milk
  #   2. call bob

notectl(["done", "9"], store)           -> 1     # out of range: stderr msg, exit 1
notectl([], store)                      -> SystemExit code 2   # no subcommand given
```

## Constraints

- Use `argparse` subparsers — one `add_parser(...)` per verb, dispatch on `args.cmd`.
- **Storage format:** one note per line in a UTF-8 text file at `store_path`. A missing
  file means "no notes yet" (don't crash — treat it as empty). Document your format in a
  comment.
- `done` is **idempotent-ish**: marking an already-done note again is fine (return `0`,
  don't double-prefix).
- Distinguish the two failure kinds: **no subcommand / bad `N` type** is a *usage* error
  (argparse → exit 2); **`N` out of range** is a *runtime* error you handle (exit 1).
- Standard library only. Non-ASCII notes (e.g. `café`) must round-trip.

## Hints

<details><summary>Hint 1 — the subparser skeleton</summary>

```python
parser = argparse.ArgumentParser(prog="notectl")
sub = parser.add_subparsers(dest="cmd", required=True)

p_add = sub.add_parser("add"); p_add.add_argument("text")
sub.add_parser("list")
p_done = sub.add_parser("done"); p_done.add_argument("n", type=int)

args = parser.parse_args(argv)
```

`required=True` means "a subcommand must be given" — omitting it becomes an automatic
exit-2. After parsing, `args.cmd` is `"add"`, `"list"`, or `"done"`, and each subcommand's
own args hang off the same `args` namespace (`args.text`, `args.n`).
</details>

<details><summary>Hint 2 — dispatch, then read/write the file</summary>

`if args.cmd == "add": ...` / `elif args.cmd == "list": ...`. Read the notes with
something like `path.read_text().splitlines()` guarded by `path.exists()`; write them back
by joining with `"\n"`. Number the list with `enumerate(notes, 1)`.
</details>

<details><summary>Hint 3 — two kinds of failure</summary>

A missing subcommand or `done abc` (not an int) is caught by argparse — you do nothing,
exit 2 happens for you. But `done 9` when there are 2 notes is *your* check: print to
`sys.stderr` and `return 1`. Don't call `parser.error()` for that one — that would exit 2,
and out-of-range is a runtime condition, not a misuse of the interface.
</details>

## Run the judge

```bash
python3 -m pytest k5c-notectl
```
