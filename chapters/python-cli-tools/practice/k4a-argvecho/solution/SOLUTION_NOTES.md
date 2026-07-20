# argvecho — solution notes

**The idiom.** One pass over `argv` with a single boolean latch (`end_of_options`).
Order matters: test the *marker* and the *bare dash* **before** the generic
`startswith("-")`, or you'd misclassify them. Once the latch is set, you stop
interpreting entirely and shovel every remaining token into `positionals`.

**Why it's the idiomatic shape.** Real argument parsers are a small state machine, and
this is its simplest form: a "still reading options" state and an "options are over"
state, with `--` as the transition. Classifying by `startswith("-")` is exactly the
first thing any hand parser does — an option is a token in *option position* that looks
like a flag.

**The two traps this drills.**

- **`--` (end-of-options).** Every well-behaved Unix tool honours it so you can name a
  file that starts with a dash: `rm -- -rf` deletes a file literally called `-rf`. The
  marker is *consumed* — it never appears in the output.
- **Bare `-`.** By near-universal convention `-` means "read stdin here" (`cat file - other`
  splices stdin between two files). It looks like an option but is a *positional*. Getting
  this wrong is a classic real-world bug.

**What it mirrors.** This is the classification layer `argparse` runs before it ever
looks at *which* options you declared: split the raw list into optionals and positionals,
respecting `--`. Phase 5 hands this whole job to `argparse`; here you did it by hand so
you know what it's doing for you.
