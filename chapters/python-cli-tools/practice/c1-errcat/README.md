# c1 — `errcat` (challenge)

**Difficulty:** Hard · **Concepts:** stdout for data + stderr for errors, per-file resilience, the exit-code contract · **Phase:** [01 — Streams & exit codes](../../01-streams.md)

## The situation

You maintain a nightly job that stitches together a set of config fragments before
handing the combined file to a deploy step:

```bash
errcat base.conf regional.conf overrides.conf > merged.conf && deploy merged.conf
```

The list of fragments is generated upstream, and every so often one of them is
missing or unreadable — a bad symlink, a permissions slip, a typo'd name. Two things
must be true when that happens, or the pipeline lies to you:

1. **The good fragments must still make it into `merged.conf`.** A single bad path
   can't blank the whole merge — that would be worse than useless.
2. **The failure must be *visible* and must *stop the deploy*.** The error text must
   go somewhere that does **not** land in `merged.conf` (or it corrupts the config),
   and the command must report failure so the `&&` short-circuits and `deploy` never
   runs on a partial file.

That is precisely the contract real `cat` honours, and your `errcat` must too:
readable files are concatenated to **stdout** in the order given; each missing or
unreadable path produces a diagnostic on **stderr** and is skipped; the process
**exit code** is `0` only if every path succeeded, and `1` if any path failed.

## Required entry point

```python
def errcat(paths: list[str], stdout, stderr) -> int:
    """Concatenate readable files in PATHS to STDOUT; report failures on STDERR.

    Returns 0 if every path was read successfully, 1 if any path failed.
    """
```

`stdout` and `stderr` are writable text file objects (the real tool passes
`sys.stdout`/`sys.stderr`; the judge passes `io.StringIO`). `paths` is a list of file
path strings.

## One end-to-end example

```python
import io

# two real, readable files: greeting.txt = "hello\n", name.txt = "world\n"
out, err = io.StringIO(), io.StringIO()
code = errcat(["greeting.txt", "name.txt"], out, err)

out.getvalue()   # 'hello\nworld\n'   — concatenated in order
err.getvalue()   # ''                 — nothing went wrong
code             # 0                  — success
```

If instead you pass a path that doesn't exist, `errcat` writes a diagnostic naming
that path to `err`, writes **nothing** for it to `out`, and returns `1`.

## Constraints

- Data goes to `stdout`; diagnostics go to `stderr`. Never mix them — a byte of error
  text in `stdout` corrupts `merged.conf`.
- Read files as UTF-8 text. Don't open/close `stdout` or `stderr`; they're given to
  you open.
- One diagnostic line per failing path; the message must mention the offending path.
- Standard library only. No `sys.exit()` inside `errcat` — *return* the code (the CLI
  wrapper is what turns a return value into a process exit).

<details><summary>Hint (only open if stuck)</summary>

Loop over the paths. Wrap each file's open-and-read in `try/except OSError` — that
one exception type covers "file not found", "permission denied", and "is a directory"
alike. On success, write the contents to `stdout`; on `OSError`, write a message to
`stderr` and remember that *something* failed. Keep going either way; decide the
return code from whether any failure happened.
</details>

## Run the judge

```bash
python3 -m pytest c1-errcat
```
