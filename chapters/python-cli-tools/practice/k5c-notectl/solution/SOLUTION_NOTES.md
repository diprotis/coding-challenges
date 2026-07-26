# k5c-notectl — solution notes

## The idiom: subparsers + dispatch

```python
sub = parser.add_subparsers(dest="cmd", required=True)
p_add  = sub.add_parser("add");  p_add.add_argument("text")
sub.add_parser("list")
p_done = sub.add_parser("done"); p_done.add_argument("n", type=int)
args = parser.parse_args(argv)
```

`add_subparsers` returns a special action; each `add_parser("verb")` gives you a **fresh,
independent parser** for that verb's own arguments. `dest="cmd"` tells argparse where to
record which verb was chosen (`args.cmd`), and `required=True` makes "no verb at all" an
automatic exit-2. After parsing, you have a flat namespace: `args.cmd` plus whatever the
chosen subparser added (`args.text` for `add`, `args.n` for `done`). The body is then a
plain dispatch — `if args.cmd == "add": ...`.

This is the entire structural trick behind `git commit -m`, `docker run -it`, and
`uv add pkg`: a top-level parser whose first positional selects a subparser.

## The two-kinds-of-failure distinction

This is the subtle part, and it's the phase-4 exit-code contract showing up again:

- **Usage errors** — no subcommand, an unknown verb, `done abc` (not an int). These are
  *"you used the interface wrong."* argparse detects them and exits **2** with usage on
  stderr. You write no code for them.
- **Runtime errors** — `done 9` when only 2 notes exist. The command was *well-formed*;
  it just couldn't be carried out. That's exit **1** with a message you print to stderr.
  Crucially, do **not** use `parser.error()` here — that would report it as exit-2 misuse.

Getting this split right is what separates a toy from a tool a shell script can trust
(`notectl done 9 || echo "no such note"`).

## Storage choices

One note per line, `[x] ` prefix for done, missing file = empty list. Reading is
`path.read_text().splitlines()` guarded by `path.exists()`; writing joins with `\n`.
Because we specify `encoding="utf-8"` on both ends, `café` and `PR #42` round-trip
cleanly — the phase-2 encoding lesson paying off. The `done` operation checks for the
prefix before adding it, so re-marking a done note is a harmless no-op.

## The real tool it mirrors

`notectl` is a stripped-down `todo.txt` / `task` CLI, and structurally it *is* `git`: a
dispatcher over subcommands. The Part B project `p05-taskcli` grows this into a
four-verb tool with JSON storage and priorities; Part C then packages that tool with a
console-script entry point. Same skeleton, more muscle.
