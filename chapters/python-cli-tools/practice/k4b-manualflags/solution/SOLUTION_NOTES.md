# manualflags — solution notes

**The idiom: an index cursor, not a `for` loop.** The whole difficulty of `-n N` is that
one flag consumes **two** tokens. A `for tok in argv` loop can't "eat the next item," so
you use a `while i < len(argv)` loop and control `i` yourself: `-v` advances by **1**,
`-n` advances by **2** (the flag *and* its value). This "advance the cursor past the
value" move is the heart of hand-rolled option parsing.

**The two usage errors, both exit 2.** A malformed *invocation* — as opposed to a runtime
failure — exits with code **2** by Unix convention (phase 4 §4.3; it's what `argparse`
does automatically). Two ways `-n` can be malformed:

- **Dangling:** `-n` is the last token, so `argv[i+1]` doesn't exist. Check
  `i + 1 >= len(argv)` *before* indexing.
- **Non-integer:** the value is present but `int(raw)` raises `ValueError`. Catch it and
  re-raise as `SystemExit(2)` with a message on **stderr**.

Both print to `sys.stderr` (never stdout) and `raise SystemExit(2)`. `raise SystemExit(n)`
is `sys.exit(n)` — it sets the process exit code, and a test can catch it with
`pytest.raises(SystemExit)`.

**The negative-number subtlety.** In `["-n", "-3", "f"]`, the `-3` looks like a flag but
is consumed as `-n`'s **value** — because once you commit to `-n` you take
`argv[i+1]` *literally* and jump the cursor past it. You never re-classify it. This is
exactly why "value in the next token" tools can accept negative numbers, and it's a real
edge every hand parser has to decide on.

**What it mirrors.** This is `argparse`'s job in miniature: `add_argument("-n", type=int)`
reads the next token and coerces it, and a bad value triggers argparse's own exit-2 usage
error. Phase 5 replaces this whole loop with a declaration — but you just built the engine
it runs.
