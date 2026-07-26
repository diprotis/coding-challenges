# c4 — `checkrun`

**Difficulty:** Hard (challenge) · **Concepts:** the CLI contract, three-way exit codes (0/1/2), stdout vs stderr, hand-parsed flags · **Phase:** [`04-argv.md`](../../04-argv.md) §4.3

## The situation

Your team gates deploys behind a shell chain: `checkrun NAME && deploy`. The whole point of
that `&&` is that `deploy` runs **only if `checkrun` succeeds** — so `checkrun` has to speak
the shell's language *exactly*. A tool that returns the wrong exit code, or prints an error
where the next command expects clean output, silently breaks the gate.

You're writing `checkrun`. It runs one named check and reports the result the way every
well-behaved Unix tool does — the right thing on the right stream, with the right exit code.

For this exercise the "check" is deterministic so the behaviour is testable: **the check
passes if `NAME` has an even number of characters, and fails if it's odd.** (Pretend that's
a real health probe; the interesting part is the *contract*, not the predicate.)

## What it must do

Usage is `checkrun [-q] NAME`.

- **Check passes** (even-length `NAME`): print `PASS: <name>` to **stdout** and succeed —
  *unless* `-q` (quiet) is given, in which case print nothing but still succeed.
- **Check fails** (odd-length `NAME`): print `FAIL: <name>` to **stderr**. The `-q` flag
  does **not** silence a failure — a failing check is always worth reporting.
- **The command line itself is wrong** (e.g. `NAME` is missing): print a `usage:` line to
  **stderr**.

Choose the three exit codes so that `checkrun NAME && deploy` does the right thing, and so
that "the check failed" and "you invoked me wrong" are distinguishable by exit code alone.
Getting those codes right — and picking the correct stream for each message — is the
challenge. (Recall the contract from §4.3: success, usage error, runtime error each have
their own code.)

## Required signature

```python
from typing import TextIO

def checkrun(argv: list[str], stdout: TextIO, stderr: TextIO) -> int:
    ...
```

`argv` is what `sys.argv[1:]` would be. Write to the `stdout` / `stderr` streams passed in
(so the tool is testable without a subprocess) and **return** the exit code as an `int`.

## One end-to-end example

```python
import io
out, err = io.StringIO(), io.StringIO()
code = checkrun(["deploy"], out, err)   # "deploy" has 6 chars -> even -> passes
# code == 0
# out.getvalue() == "PASS: deploy\n"
# err.getvalue() == ""
```

## Hint

<details><summary>One hint</summary>
Three outcomes, three exit codes, and each code is paired with a specific stream. Decide,
for <em>every</em> path through the function, both which code you return and which stream
(if any) you write to — then make sure a non-zero code never leaves anything on stdout.
</details>

## Run the judge

```bash
python3 -m pytest c4-checkrun
```
