# Phase 5 — `argparse`

> **In one line:** stop hand-parsing `argv` — *declare* your interface and let `argparse` parse it, validate it, print `--help`, and honour the exit-code contract for you. **Assumes:** phase 4 (the CLI contract — usage errors go to **stderr** and exit **2**; you learned to build that by hand).

Your phase-4 tool works. Then a colleague runs it with `--help` and gets a traceback instead of usage. They pass `-n banana` and it crashes on `int("banana")` instead of a clean error. They combine `-vq` and your hand-rolled loop silently ignores the `q`. Each fix is another branch in the parsing code you already found fiddly — and every other Unix tool solved these *identically*. This phase hands that entire job to the standard library.

## 5.1 Why bother — the payoff from phase 4

In phase 4 you built a CLI the hard way: you walked `sys.argv`, hunted for `-n`, grabbed the token after it, called `int()` on it, checked whether the required path was actually there, and — when something was wrong — printed a usage line to `stderr` and exited `2`. It worked. It was also fifty lines of fiddly, easy-to-get-wrong plumbing that every Unix tool re-implements identically.

Here's the reframe. All that plumbing is *mechanical*: given a description of what flags a tool takes, the parsing writes itself. So don't write it — **describe the interface and let a library do the parsing**. That library is `argparse`, and it's in the standard library. You call `add_argument` a few times to *declare* what your tool accepts; `argparse` then does the tokenising, the type conversion, the defaults, the "you forgot a required argument" errors, *and* it generates `--help` — all from your declaration.

The mental model: **you are not writing a parser, you are writing a spec, and `argparse` is the parser that reads your spec.** Everything painful in phase 4 becomes a keyword argument.

![You declare six CLI jobs with one keyword each; argparse does them. By hand (phase 4, red) each was its own block of code; declared (phase 5, green) each is free or a single kwarg.](assets/figures/fig-5-free-ledger.png)

> **Quick check:** In phase 4, roughly how many lines did it take to make a bad flag print usage to stderr and exit 2? In phase 5, how many? <details><summary>Answer</summary>Phase 4: a block — detect the bad flag, `print(..., file=sys.stderr)`, `sys.exit(2)`. Phase 5: **zero**. `parse_args` does it the moment your declaration says the input is invalid. You write the *interface*, not the *error handling*.</details>

## 5.2 The core API — declare, then parse

There are exactly three shapes of command-line argument, and `add_argument` covers all three:

- **Positional** — required, order matters, no dash: `parser.add_argument("path")`.
- **Option** — a named value: `parser.add_argument("-n", "--lines", type=int, default=10)`.
- **Flag** — a boolean switch, present-or-absent: `parser.add_argument("-v", "--verbose", action="store_true")`.

Put them together and you've declared a small tool's whole interface:

```python
import argparse

parser = argparse.ArgumentParser(prog="fhead", description="Show the first lines of a file.")
parser.add_argument("path")                                       # positional (required)
parser.add_argument("-n", "--lines", type=int, default=10)        # option with a value
parser.add_argument("-v", "--verbose", action="store_true")       # flag -> bool

args = parser.parse_args(["report.log", "-n", "5"])
```

`parse_args` hands back a **`Namespace`** — a plain object whose attributes are your arguments. Print it and you see exactly what was parsed:

```text
Namespace(path='report.log', lines=5, verbose=False)
```

You read the values off it by name: `args.path` is `'report.log'`, `args.lines` is the **integer** `5` (because `type=int` ran the conversion), and `args.verbose` is `False` (the flag wasn't given). Note the naming rule: `argparse` names each attribute after the **long** option with dashes turned to underscores — `--lines` becomes `args.lines`, `--dry-run` would become `args.dry_run`.

![argv flows into the ArgumentParser you declared, through parse_args, out as a Namespace your logic reads. Two branches leave parse_args for free: a bad flag or missing arg goes to stderr with exit 2 (red); -h prints help to stdout with exit 0 (accent).](assets/figures/fig-5-argparse-flow.png)

A few more declarations you'll reach for constantly, all keyword arguments to `add_argument`:

| keyword | what it does | example |
|---------|--------------|---------|
| `type=` | run a converter/validator on the raw string | `type=int`, `type=Path` |
| `default=` | value when the option is absent | `default=10` |
| `choices=` | restrict to a fixed set (else usage error) | `choices=["low","med","high"]` |
| `required=` | make an *option* mandatory | `required=True` |
| `nargs=` | how many values to consume | `"?"` (0 or 1), `"*"` (0+), `"+"` (1+) |
| `metavar=` | the placeholder name shown in `--help` | `metavar="LIST"` |

> **Quick check:** You declare `add_argument("-n", "--lines", type=int, default=10)`. What is `args.lines`, and its type, after parsing `["file.txt"]` (no `-n`)? <details><summary>Answer</summary>`10`, an `int`. The option was absent, so the `default` applies — and the default is used *as-is* (it isn't run through `type`, so give a default that's already the right type). Had you passed `-n 5`, you'd get the int `5`; `type=int` converts the string `"5"` for you.</details>

## 5.3 The exit-code freebie

This is the part that should make phase 4 feel worth it. When `parse_args` sees input that violates your declaration — a missing positional, an unknown flag, `-n abc` where you asked for `type=int`, a value outside `choices=` — it calls `parser.error(...)` internally, which **prints a usage message to `stderr` and calls `sys.exit(2)`**. That is *exactly* the contract you hand-built in phase 4, now automatic and consistent.

And `-h`/`--help` is the mirror image: `argparse` prints the generated help text to `stdout` and calls `sys.exit(0)` — because asking for help is a *successful* request, not an error. Two different streams, two different exit codes, both correct, both free.

Because these paths call `sys.exit`, they raise `SystemExit`. That's why the katas test them like this:

```python
import pytest

def test_missing_required_arg_exits_2():
    with pytest.raises(SystemExit) as exc:
        greet([])                 # no NAME -> argparse bails out
    assert exc.value.code == 2    # the usage-error code, straight from argparse

def test_help_exits_0():
    with pytest.raises(SystemExit) as exc:
        greet(["-h"])
    assert exc.value.code == 0    # help is a success
```

You will assert exactly these codes in `k5a`. `SystemExit` carries the exit code in `.code`, so `exc.value.code` is what a shell's `$?` would see.

## 5.4 `type=` is a validator, not just a converter

`type=` accepts *any* callable that takes a string and returns a value. `int`, `float`, and `pathlib.Path` are the common ones, but you can pass your own function — and if it raises `argparse.ArgumentTypeError`, `argparse` turns that into the standard usage error + exit 2. That's how you validate input *at parse time* without writing a single `if`:

```python
def field_list(spec: str) -> list[int]:
    try:
        return [int(part) for part in spec.split(",")]     # "1,3" -> [1, 3]
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected a comma list of ints, got {spec!r}")

parser.add_argument("-f", "--fields", type=field_list, required=True)
```

Now `args.fields` is already a validated `list[int]`, and `-f abc` becomes an exit-2 usage error automatically. You'll build this exact validator in `k5b`.

A word on `argparse.FileType`. `argparse` *can* open files for you (`type=argparse.FileType("r")`), but it's awkward in practice: it opens the file *during parsing*, before your real logic runs, so "file not found" surfaces as a usage error rather than a runtime one you control. The idiomatic choice for a real tool is to declare a **path string** and `open()` it yourself — which dovetails with the next idea.

## 5.5 Reading stdin when no file is given

A proper filter reads a named file *or* falls back to `stdin` — that's how `cat file` and `… | cat` are the same program. With `argparse` the fallback is one declaration: make the file positional optional with `nargs="?"`.

```python
parser.add_argument("file", nargs="?")          # args.file is a path, or None
...
source = open(args.file, encoding="utf-8") if args.file else sys.stdin
```

`nargs="?"` means "zero or one." Given a path, `args.file` is that string; given nothing, it's `None`, and `None` is your signal to read the stream instead. (You'll also see the `default="-"` convention, where the literal `-` means stdin — same idea, different sentinel.) This ties straight back to Part A: the tool doesn't care whether its bytes come from a file or a pipe, and `argparse` makes offering both trivial. `k5b`'s `csvcut` and `c5`'s `jsonpp` both lean on this.

## 5.6 Subcommands — one program, several verbs

Here's the structural idea that makes `argparse` worth learning properly. Tools like `git`, `docker`, and `uv` aren't one command — they're a *family* of commands under one name: `git add`, `git commit`, `git log`. Each verb has its own arguments (`git commit -m "..."` takes `-m`; `git log` doesn't). `argparse` models this directly with **subparsers**:

```python
parser = argparse.ArgumentParser(prog="notectl")
sub = parser.add_subparsers(dest="cmd", required=True)   # dest: where the verb is stored

p_add = sub.add_parser("add")                            # a fresh parser, just for "add"
p_add.add_argument("text")

sub.add_parser("list")                                   # "list" takes nothing

p_done = sub.add_parser("done")
p_done.add_argument("n", type=int)                       # "done" takes an int

args = parser.parse_args(["add", "buy milk"])
# -> Namespace(cmd='add', text='buy milk')
```

Each `add_parser("verb")` returns an **independent parser** for that verb's own arguments. `dest="cmd"` records *which* verb was chosen, so after parsing you dispatch on it: `if args.cmd == "add": ...`. `required=True` means "a verb is mandatory" — omit it and you get an automatic exit-2.

![notectl's root parser fans out through add_subparsers into three independent subparsers — add (takes TEXT), list (takes --all), done (takes N) — each owning its own arguments. This is the git commit / docker run / uv add pattern.](assets/figures/fig-5-subcommand-tree.png)

That's the whole trick behind every multi-verb CLI you use. You'll build it in `k5c` (`notectl`, three verbs) and grow it into a real four-verb tool with persistent storage in this phase's project, `p05-taskcli`.

> **Quick check:** You declare subparsers `add`, `list`, `done` with `required=True`. What happens when the user runs your tool with **no** subcommand at all? <details><summary>Answer</summary>`argparse` treats the missing verb like any missing required argument: usage message to **stderr**, `SystemExit` with code **2**. That's why `notectl []` (empty argv) is an exit-2 test in `k5c`. Drop `required=True` and instead `args.cmd` comes back `None` and you'd have to handle it yourself — so keep it required.</details>

## Exercises

**E5.1 — The contract, precisely (reader-solved).** A user runs your `argparse` tool but forgets a required positional argument. Answer three things: (a) what exit code does the process end with, (b) which stream does the message appear on — `stdout` or `stderr`, and (c) what Python exception is raised internally to make that happen? <details><summary>Answer</summary>(a) Exit code **2**. `argparse`'s convention (inherited from Unix tools) is that **2 = command-line usage error**, distinct from 1 = a runtime failure and 0 = success. (b) **`stderr`** — usage/error text is diagnostic output, so it must not pollute `stdout` (which is the tool's real result, possibly piped into another program). (c) **`SystemExit`**, raised by the `sys.exit(2)` inside `parser.error()`. It's a `BaseException`, not an `Exception`, so a bare `except Exception:` won't swallow it — which is why tests catch it with `pytest.raises(SystemExit)` and read `exc.value.code`. This is the phase-4 contract, now enforced for you.</details>

**E5.2 — Watch the freebie fire (hands-on).** In a scratch directory, write a five-line script `demo.py` with an `ArgumentParser`, one positional `path` and one `-n/--number` with `type=int`, then `print(parser.parse_args())`. In a real terminal, run each of these and record what you see and what `echo $?` prints immediately after:

```bash
python3 demo.py --help          # then: echo $?
python3 demo.py                 # then: echo $?   (no positional)
python3 demo.py foo -n notanint # then: echo $?
python3 demo.py foo -n 5        # then: echo $?
python3 demo.py foo -n 5 2>/dev/null   # where did the error text go?
```

You should see `0` after `--help`, `2` after the two bad invocations (with a `usage:` line), and `0` after the good one. The last line proves the error text is on `stderr` — redirecting `stderr` to `/dev/null` makes an error invocation print *nothing* while still exiting non-zero. That's the whole phase in one experiment: you declared the interface, and `argparse` handled help, errors, streams, and exit codes.

**Practice:** now do the three katas — [`k5a-greet`](practice/k5a-greet/) (E, your first parser: positional + flag + `type=int` option), [`k5b-csvcut`](practice/k5b-csvcut/) (M, a custom `type=` validator + optional-file-or-stdin), and [`k5c-notectl`](practice/k5c-notectl/) (H, subcommands + dispatch) — then the challenge [`c5-jsonpp`](practice/c5-jsonpp/) (H, a `json` reformatter with a genuinely tricky mutually-exclusive edge). Finish Part B with the project [`p05-taskcli`](practice/p05-taskcli/): a complete multi-verb task tracker with persistent storage and a real `main()` entry point — **the tool you'll package in Part C.** See the PRACTICE MAP in the [roadmap](roadmap.md).

> **Gate 5** — all `practice/k5*` and `practice/c5-jsonpp` judges green, `p05-taskcli`'s acceptance suite green, and the self-checks ticked before Phase 6. You should be able to build a positional/option/flag parser *and* a subcommand tree from memory, and explain which exit code goes with which kind of failure.

**Next:** [`06-pyproject.md`](06-pyproject.md) — Part C opens. You've built `taskcli`; now we package it — a `pyproject.toml`, a `src/` layout, and a console-script entry point that turns `taskcli:main` into a command on your PATH.
