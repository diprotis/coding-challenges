# checkrun — solution notes

**The point: three exit codes, three destinations.** This challenge is the CLI contract
(phase 4 §4.3) compressed into one function. Every branch pairs an **exit code** with an
**output stream**:

| Outcome | Stream | Exit code |
|---|---|---|
| check passed | `stdout` (`PASS: <name>`) | `0` |
| check failed | `stderr` (`FAIL: <name>`) | `1` |
| bad invocation | `stderr` (usage line) | `2` |

`checkrun && deploy` only runs `deploy` when `checkrun` exits **0** — so a *failed check*
(exit 1) and a *misused command* (exit 2) both correctly stop the chain, while telling
very different stories to a human reading stderr.

**Why three separate codes matter.** Collapsing "check failed" and "you typed the command
wrong" into one non-zero code destroys information. Exit 2 says *fix your command line*;
exit 1 says *your command line was fine, the check itself failed*. Standard tools (grep,
diff, `argparse`) reserve 2 for usage errors precisely so scripts and humans can tell the
difference.

**Design decisions in the spec (all judged):**

- **`-q` suppresses success, never failure.** Quiet mode silences the routine `PASS`
  chatter, but a `FAIL` is important — it always goes to stderr. This mirrors how real
  tools keep errors visible even when `--quiet`.
- **`stdout` stays clean on failure and on usage errors.** Diagnostics belong on stderr so
  they don't corrupt a downstream pipe reading stdout.
- **Streams are injected, not global.** Taking `stdout`/`stderr` as parameters (instead of
  `print(...)` to the real ones) is what lets the judge drive it with `io.StringIO` and
  read back exactly what was written — no subprocess, no capture hackery. A thin
  `main()` would call `checkrun(sys.argv[1:], sys.stdout, sys.stderr)` and
  `raise SystemExit(...)` with the returned code.

**The hidden edges.** The README only showed the pass/fail/missing-name cases. The judge
also checks: an **unknown flag** (`-x`) is a usage error (exit 2, not silently ignored);
**two positionals** is a usage error (exactly one NAME); and the **empty string** has
length 0, which is even, so it *passes* — consistent with the stated rule even though it
looks odd. A robust parser rejects what it doesn't understand rather than guessing.

**What it mirrors.** This is the skeleton of any check-style CLI — a linter, a test
runner, a health probe — and the exact behaviour `argparse` gives you for free on the
exit-2 branch (phase 5). The even-length "check" is a deterministic stand-in; swap in a
real predicate and the contract is unchanged.
