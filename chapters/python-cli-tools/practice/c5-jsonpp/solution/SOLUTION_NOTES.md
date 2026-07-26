# c5-jsonpp — solution notes

## The shape

Three responsibilities, three clean pieces:

1. **Source** — `file` is `nargs="?"`, so `args.file` is a path or `None`; `None` →
   `stdin.read()`. The classic filter fallback.
2. **Format** — `json.dumps` is the whole engine. `indent=N` pretty-prints; `separators=(",",
   ":")` compacts (the defaults leave a space after each `,` and `:`, which compact mode
   removes).
3. **Exit codes** — the phase-4 contract, three-way: `0` success, `1` bad *input*
   (malformed JSON or unreadable file — a runtime problem), `2` bad *command line* (argparse
   raises `SystemExit(2)`). Note we *return* 1 but *never raise* it: invalid JSON is data we
   were asked to handle, not a crash.

## The trap this challenge is really about

The obvious way to forbid `--indent` and `--compact` together is a mutually-exclusive
group:

```python
group = parser.add_mutually_exclusive_group()
group.add_argument("--indent", type=int, default=2)   # <-- the bug
group.add_argument("--compact", action="store_true")
```

Run `jsonpp --indent 2 --compact` against that and it **does not error** — it happily
returns `Namespace(indent=2, compact=True)`. Why? argparse only registers an option as
"seen" for conflict-checking when its parsed value is *not* the action's default. In
CPython's `_parse_known_args`:

```python
# assuming that actions that use the default value don't really count as "present"
if argument_values is not action.default:
    seen_non_default_actions.add(action)
    for conflict_action in action_conflicts.get(action, []):
        ...
```

Since you passed `--indent 2` and the default *is* `2`, the value equals the default, the
action is treated as absent, and the conflict is never raised. Pass `--indent 8 --compact`
and it *does* error — an inconsistency that would bite a user. (The judge tests exactly the
`--indent 2 --compact` case.)

**The fix:** give the value option `default=None` inside the group and resolve the real
default yourself after parsing:

```python
group.add_argument("--indent", type=int, default=None)
...
indent = 2 if args.indent is None else args.indent
```

Now *any* explicit `--indent` (even `2`) differs from the `None` default, counts as
present, and the group rejects the combination. A manual `if args.indent is not None and
args.compact: parser.error(...)` is an equally valid fix.

## The real tool it mirrors

This is `jq .` (or `python -m json.tool`, which is almost this exact program). The
transferable lesson beyond JSON: **mutually-exclusive options interact with defaults**, so
when "did the user actually pass this?" matters, use a sentinel default (`None`) rather
than the real default value.
