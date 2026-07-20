# k5a — `greet`: your first argparse tool

**Difficulty:** Easy · **Tags:** `argparse`, positionals, `store_true`, `type=int`, exit codes
· **Phase:** [`05-argparse.md`](../../05-argparse.md)

## The scenario

You're wiring up a deploy bot. When a build finishes it should print a friendly line
like `Hello, ada!` naming whoever kicked it off — and for the CI log you sometimes want
it SHOUTED so it's easy to `grep`, and sometimes repeated a few times so it's hard to
miss in a wall of output. Rather than hand-parse `sys.argv` (you did that in phase 4),
you'll **declare** the interface with `argparse` and let it do the parsing, the `--help`,
and the error handling.

## The tool

`greet` echoes the classic first-CLI greeting, with two knobs. It's the "hello world" of
argument parsing: one positional, one flag, one option — exactly the three shapes every
CLI is built from.

## Signature

```python
import argparse

def build_parser() -> argparse.ArgumentParser:
    """Return the argparse parser for greet (so the judge can inspect it)."""

def greet(argv: list[str]) -> str:
    """Parse ARGV, return the greeting text. May raise SystemExit via argparse."""
```

- `NAME` — a **positional** (required). The name to greet.
- `-u` / `--upper` — a **flag** (`action="store_true"`). Uppercase the greeting.
- `-n N` / `--times N` — an **option** taking an `int` (`type=int`), **default `1`**. How
  many times to repeat the greeting.

`greet` builds one line, `"Hello, {NAME}!"`, uppercases it if `--upper` was given, and
returns it repeated `N` times **joined by newlines** (no trailing newline).

## Examples

| `argv` | return value |
|--------|--------------|
| `["ada"]` | `"Hello, ada!"` |
| `["ada", "--upper"]` | `"HELLO, ADA!"` |
| `["ada", "-n", "3"]` | `"Hello, ada!\nHello, ada!\nHello, ada!"` |
| `["ada", "-u", "-n", "2"]` | `"HELLO, ADA!\nHELLO, ADA!"` |

And two behaviours you get **for free** from argparse (the judge checks them):

| `argv` | what happens |
|--------|--------------|
| `[]` (no NAME) | prints a usage error to **stderr**, raises `SystemExit` with code **2** |
| `["-h"]` | prints help to **stdout**, raises `SystemExit` with code **0** |

## Constraints

- Use `argparse`. Do not read `sys.argv` yourself and do not hand-split flags.
- `greet(argv)` takes the argument list explicitly (so the judge can call it) — pass
  `argv` into `parse_args(argv)`.
- Standard library only.

## Hints

<details><summary>Hint 1 — the three add_argument shapes</summary>

A positional is just a name: `parser.add_argument("name")`. A flag is
`parser.add_argument("-u", "--upper", action="store_true")` (present → `True`, absent →
`False`). An option with a value and a default is
`parser.add_argument("-n", "--times", type=int, default=1)`.
</details>

<details><summary>Hint 2 — you don't handle the error cases</summary>

You never write `if name is None: sys.exit(2)`. When `argv` is `[]`, `parse_args` sees a
missing required positional, prints the usage line to stderr, and calls `sys.exit(2)`
itself. Likewise `-h` is handled entirely inside `parse_args`. Your job is only the happy
path.
</details>

<details><summary>Hint 3 — repeating the line</summary>

After parsing, `args.times` is already an `int`. `"\n".join([line] * args.times)` gives
you the repeated block with newlines between (and none trailing).
</details>

## Run the judge

```bash
python3 -m pytest k5a-greet
```
