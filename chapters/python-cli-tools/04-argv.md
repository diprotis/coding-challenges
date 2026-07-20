# Phase 4 — `argv` & the CLI contract

> **In one line:** the shell hands your program a plain list of strings, and a well-behaved tool interprets that list and answers on the right stream with the right exit code. **Assumes:** phases 1–3 — especially phase 1's `stdin`/`stdout`/`stderr` streams and exit codes, which are the whole payoff here.

You run `grep -n TODO *.py` a hundred times a day and never think about what `grep` actually *receives*. Here's the thing that trips up everyone writing their first real tool: by the time your Python starts, the shell has already **torn that line apart**. It split on spaces, expanded `*.py` into a dozen filenames, and stripped your quotes. Your program never sees `grep -n TODO *.py`. It sees a list. This phase is about that list — what's in it, how to pull flags out of it by hand, and the unwritten contract every Unix tool honours once it has. Part A gave you the streams; now you learn the *grammar* that uses them.

## 4.1 `sys.argv` — the raw list

**Intuition.** When you type a command, the **shell** (bash, zsh) is the first program to touch it. It splits the line on whitespace into *tokens*, expands globs like `*.txt` into real filenames, strips the quotes it used for grouping, and hands the resulting list of strings to your program. Python drops that list into `sys.argv`. **`sys.argv[0]` is the program name; `sys.argv[1:]` are the arguments you have to make sense of.** Every argument is a `str` — there are no ints, no booleans, no "flags" yet. Those are meanings *you* impose.

**Worked example.** Save a two-line script and run it — this is real output from Python 3.12:

```console
$ cat showargv.py
import sys
print(sys.argv)

$ python3 showargv.py -n 5 data.txt
['showargv.py', '-n', '5', 'data.txt']
```

Four strings. Note `'5'` is a *string*, not the number 5 — coercion is your job. Now watch the shell do work *before* Python wakes up:

```console
$ python3 showargv.py "hello world" x
['showargv.py', 'hello world', 'x']      # quotes grouped 2 words into 1 token

$ python3 showargv.py *.txt              # dir has a.txt, b.txt
['showargv.py', 'a.txt', 'b.txt']        # the shell expanded the glob, not Python
```

Your program never sees the `*` or the quote characters. This is **the shell did it already** — the handle worth remembering. On Windows the story differs (there's no glob expansion by the shell), which is one reason parsing libraries exist.

**Diagram.**

![The command `mytool -n 5 data.txt` after the shell splits it: argv[0] is the program name, argv[1:] are three strings your program must interpret. The shell already split on whitespace, expanded globs, and stripped quotes before Python started.](assets/figures/fig-4-argv-anatomy.png)

**Code.** Reading the list is nothing special — it's just a `list[str]`:

```python
import sys

def main() -> int:
    args = sys.argv[1:]          # drop the program name at [0]
    print(f"got {len(args)} args: {args}")
    return 0
```

> **Quick check:** for `python3 tool.py foo`, what is `sys.argv[0]`, and how many items are in `sys.argv`? <details><summary>Answer</summary>`sys.argv[0]` is `'tool.py'` (the script path, *not* `'python3'` and *not* `'foo'`). `sys.argv` has **2** items: `['tool.py', 'foo']`. Your arguments are `sys.argv[1:]`, which is `['foo']`.</details>

## 4.2 Parsing by hand

**Intuition.** To turn that flat list into settings, you walk it left to right and sort each token into one of two buckets: **options** (start with `-`, like `-n` or `--lines`) tune behaviour; **positionals** (everything else, like filenames) are the things to act on. Sounds easy — until you meet the ways humans write options.

**Worked example.** The same "give me 5" can arrive four ways, and each is a *different* token list (verified on 3.12):

| You type | `sys.argv[1:]` | What the value looks like |
|---|---|---|
| `-n 5` | `['-n', '5']` | value is the **next** token |
| `-n5` | `['-n5']` | value is **glued on**, one token |
| `--lines=5` | `['--lines=5']` | value is after **`=`**, one token |
| `-ab` | `['-ab']` | **two** flags `-a -b` packed together |

So `-n 5` means "when I see `-n`, grab the next token as its value and skip ahead" — a **cursor advance** of two, not one. But `-n5`, `--lines=5`, and combined `-ab` each need *different* unpacking. Add the **`--` end-of-options marker** — everything after a bare `--` is positional even if it starts with `-`, so you can name a file literally called `-weird.txt` — and a "simple" loop sprouts a branch for every case. This is exactly why phase 5 reaches for `argparse`: doing it *all* correctly by hand is tedious and easy to get subtly wrong.

**Code.** The core loop, handling the two most common forms — the `-x value` pair (cursor advance) and boolean flags:

```python
def parse(argv: list[str]) -> dict:
    n, verbose, files = None, False, []
    i = 0
    while i < len(argv):            # index cursor, NOT `for` — we must skip ahead
        tok = argv[i]
        if tok == "-n":
            n = int(argv[i + 1])    # value is the NEXT token...
            i += 2                  # ...so advance PAST it
        elif tok == "-v":
            verbose = True
            i += 1
        else:
            files.append(tok)
            i += 1
    return {"n": n, "verbose": verbose, "files": files}
```

A `for` loop can't "eat the next token," so you drive an index yourself. That's the whole trick — and the kata `k4b-manualflags` makes you harden it against `-n` with nothing after it.

> **Quick check:** why can't you write the `-n` case with a plain `for tok in argv` loop? <details><summary>Answer</summary>Because `-n`'s value lives in the **following** token, and a `for` loop advances by exactly one each iteration — it can't consume two items and skip the second. You need a manual index (`while i < len(argv)`) so that after reading `argv[i+1]` as the value you can do `i += 2` and not re-process it as its own argument.</details>

## 4.3 The CLI contract

**Intuition.** Every Unix filter — `cat`, `grep`, `sort`, and the `wc` you'll build — honours the same unwritten agreement, so they all compose in pipes and `&&` chains. It has four clauses:

1. **Input:** read the named files, *or* read **stdin** when none are given (so `tool < f` and `cmd | tool` work).
2. **Output:** results go to **stdout** — and *only* results, so the next command in a pipe gets clean data.
3. **Errors:** messages and usage go to **stderr**, never stdout.
4. **Exit code:** **0** = success · **2** = *usage* error (bad flag, missing argument) · **1** = *runtime* error (file not found, I/O failure).

Those exit codes are the load-bearing part. A shell's `checkrun && deploy` runs `deploy` only if `checkrun` exits **0**; splitting failure into 2 (*you typed it wrong*) and 1 (*the run itself failed*) lets scripts and humans tell a misuse from a genuine failure. `argparse` (phase 5) automates clause-4's exit-2 half for you — it prints usage to stderr and exits 2 on a bad flag, for free.

**Worked example.** `errcat missing.txt` (from phase 1's cast): the file doesn't exist, so nothing goes to stdout, `errcat: missing.txt: No such file` goes to **stderr**, and the process **exits 1**. Contrast `errcat --frobnicate`: `--frobnicate` isn't a real flag, so it's a *usage* error — usage line to stderr, **exit 2**. Same tool, two different non-zero codes, two different meanings.

**Diagram.**

![The CLI contract as a decision flow: from sys.argv[1:], if args are unusable exit 2 with usage on stderr (red); otherwise pick input (file arg or stdin), process, and either send the result to stdout with exit 0 (green) or, on a runtime error, send a message to stderr with exit 1 (red).](assets/figures/fig-4-cli-contract.png)

**Code.** The shape of a contract-honouring `main`:

```python
import sys

def main(argv: list[str]) -> int:
    if not argv:
        print("usage: mytool FILE...", file=sys.stderr)
        return 2                      # usage error
    try:
        with open(argv[0], encoding="utf-8") as f:
            sys.stdout.write(f.read())  # result -> stdout
    except FileNotFoundError as e:
        print(f"mytool: {e}", file=sys.stderr)
        return 1                      # runtime error
    return 0                          # success
```

> **Quick check:** a user passes a flag your tool doesn't recognise. Which exit code, and to which stream does the message go? <details><summary>Answer</summary>Exit code **2** (a *usage* error — the command line was malformed), and the message goes to **stderr**. Reserve **1** for runtime failures like a missing file. Nothing should go to stdout.</details>

## 4.4 `main(argv=None)` and `if __name__ == "__main__"`

**Intuition.** You want two things at once: the file should *run* when executed as a script, and its logic should be *callable* from a test without spawning a subprocess. Two small idioms buy both.

`if __name__ == "__main__":` is the guard. When Python runs a file directly, it sets that file's `__name__` to the string `"__main__"`; when the file is *imported*, `__name__` is the module's name instead. Verified on 3.12: running `mod.py` prints `__name__ is __main__`, but `import mod` prints `__name__ is mod`. So code under the guard runs on execution but stays quiet on import — which is what lets a test `import` your module without side effects.

The second idiom is the **`argv=None` seam**: default `argv` to `None`, and fall back to `sys.argv[1:]` only when it *is* None. A test can then call `main(["-n", "5"])` directly and check the return code — no process, no captured output plumbing.

**Code.** The canonical bottom-of-file pattern, which recurs through Part C:

```python
import sys

def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv   # the testable seam
    ...
    return 0

if __name__ == "__main__":
    raise SystemExit(main())      # main's return value becomes the exit code
```

`raise SystemExit(main())` (equivalently `sys.exit(main())`) turns whatever `main` returns into the process exit code — so returning `2` from `main` really does exit the process with 2. A test catches it with `pytest.raises(SystemExit)`.

> **Quick check:** why default `argv` to `None` and reassign, instead of writing `def main(argv=sys.argv[1:])`? <details><summary>Answer</summary>Default arguments are evaluated **once**, when the function is defined — so `sys.argv[1:]` would be captured at import time and frozen, ignoring anything a caller (or the real command line) provides later. The `None` sentinel defers the `sys.argv` lookup to *call* time, and still lets a test pass its own list.</details>

## Exercises

**E4.1 — Hand-parse a tricky line.** A user runs `tool -ab -n 5 -- -weird.txt`. First write out `sys.argv[1:]`, then sort every token into `options` and `positionals` using the phase's rules (combined short flags count as separate options; `-n` takes a value; `--` ends options). <details><summary>Answer</summary>The shell splits on whitespace into `['-ab', '-n', '5', '--', '-weird.txt']` (verified on 3.12 — `-ab` stays one token; the shell does **not** unpack it, *you* do). Now interpret:

- `-ab` → combined short flags → options `-a` and `-b`.
- `-n` → an option that takes a value; its value is the next token, `5`.
- `--` → the end-of-options marker; **consumed**, not stored. Everything after is positional.
- `-weird.txt` → after `--`, so it's a **positional** despite the leading `-`.

Result: **options** `['-a', '-b', '-n']` with `-n`'s value `5`; **positionals** `['-weird.txt']`. Without the `--`, `-weird.txt` would have been misread as a bundle of flags — which is exactly the bug `--` exists to prevent.</details>

**E4.2 — See the shell split, hands-on.** In a real terminal, write the 3-line `showargv.py` from §4.1 (`import sys` / `print(sys.argv)`), then run it four ways and predict each list *before* you hit enter: `python3 showargv.py a b c`; then with a quoted arg `python3 showargv.py "a b" c`; then a glob `python3 showargv.py *.md` (in a dir with a couple of `.md` files); then `python3 showargv.py -n5 -- -x`. Notice what the *shell* changed versus what your program received — the quotes vanish, the glob expands, `-ab`/`-n5` stay glued, and `--` arrives as its own token for you to handle.

**Practice:** now do the katas [`k4a-argvecho`](practice/k4a-argvecho/) (Easy — classify a raw arg list into options/positionals, honouring `--` and bare `-`) and [`k4b-manualflags`](practice/k4b-manualflags/) (Medium — parse `-n N`/`-v`/files by hand with exit-2 usage errors), then the challenge [`c4-checkrun`](practice/c4-checkrun/) (Hard — obey the full three-way exit-code contract). See the PRACTICE MAP in [`roadmap.md`](roadmap.md).

> **Gate 4** — all `practice/k4*` and `practice/c4*` judges green + the self-check boxes ticked before Phase 5. You should be able to say what `sys.argv` holds for a given command, hand-parse `-n 5` vs `-n5`, and name the exit code for a usage error without looking.

**Next:** [`05-argparse.md`](05-argparse.md) — hand this whole parsing-and-usage-error job to `argparse` and get `--help`, type coercion, and exit-2 handling for free.
