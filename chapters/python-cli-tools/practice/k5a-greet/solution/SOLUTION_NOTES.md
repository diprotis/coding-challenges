# k5a-greet — solution notes

## The idiom

Three `add_argument` calls, three shapes — this is the whole vocabulary of a flat CLI:

```python
parser.add_argument("name")                                  # positional (required)
parser.add_argument("-u", "--upper", action="store_true")    # flag  -> bool
parser.add_argument("-n", "--times", type=int, default=1)    # option -> value
```

Then `args = parser.parse_args(argv)` and you read `args.name`, `args.upper`,
`args.times`. Note that argparse names the attribute after the **long** option with
dashes turned to underscores (`--times` → `args.times`), and `type=int` means
`args.times` is already an `int` — no `int(...)` on your side.

## Why it's idiomatic

Compare with phase 4, where you tokenised `argv`, looked for `-n`, grabbed the next
element, `int()`-ed it, and hand-wrote the "missing NAME" error. Here you *declare* those
requirements and argparse enforces them. The two "free" behaviours the judge checks —

- **missing `NAME` → exit 2, usage on stderr**, and
- **`-h` → help on stdout, exit 0** —

are not code you wrote. `parse_args` raises `SystemExit` for you. That's the phase-4 CLI
contract (usage errors are exit 2, informational output is exit 0) delivered
automatically.

## The real tool it mirrors

Every classic Unix filter has this exact anatomy: a positional target plus a couple of
flags. `head -n 5 file.txt` is a positional (`file.txt`), an option with a value
(`-n 5`), nothing more. `greet` is that skeleton with the counting stripped out — the
`-n N` repeat knob teaches `type=int` + `default` without going anywhere near line
counting.
