# k9b — `shebang`

**Difficulty:** Easy · **Concepts:** shebang lines, the executable bit, `os.chmod` + `stat`, idempotence · **Phase:** [09 — Shipping executables](../../09-executables.md)

## The scenario

You have a handy one-file utility, `report.py`, and you're tired of typing
`python3 report.py`. You want to drop it in `~/bin`, `chmod +x` it, and just run
`./report`. Two Unix conventions make that work: a **shebang** (`#!/usr/bin/env
python3`) as the first line tells the kernel which interpreter to run the file
with, and the **execute bit** tells the shell it's allowed to run at all. Your
build step calls `make_executable` on freshly generated scripts to apply both —
and it must be safe to run repeatedly, because the build runs on every commit.

## The tool

This is `chmod +x` plus prepending a shebang, done in Python. It's the exact
finishing move you'd apply to a generated script (or to a zipapp — the `-p` flag in
`k9a` does the shebang half for you). The interpreter defaults to the portable
`/usr/bin/env python3`, which looks up `python3` on the user's PATH rather than
hard-coding an interpreter path.

## Signature

```python
def make_executable(path: str, interpreter: str = "/usr/bin/env python3") -> None:
    """Prepend a `#!<interpreter>` shebang to PATH and set its executable bit."""
```

Returns `None`; it modifies the file in place.

## Examples

Start with `tool.py` containing `print("hi")\n`:

```python
make_executable("tool.py")
# tool.py now starts with:  #!/usr/bin/env python3
# followed by the original:  print("hi")
# and os.access("tool.py", os.X_OK) is now True
```

A custom interpreter:

```python
make_executable("tool.py", interpreter="/usr/bin/python3")
# first line becomes:  #!/usr/bin/python3
```

## Constraints

- After the call, the **first line** is exactly `#!<interpreter>` and the file is
  **executable** by the owner (`os.access(path, os.X_OK)` is `True`).
- **Preserve the original content** below the shebang, byte-for-byte.
- Set the execute bit with `os.chmod`, keeping the existing permission bits —
  don't clobber read/write. (Look at `os.stat(path).st_mode` and the `stat` module.)
- Standard library only.

## Hints

<details><summary>Hint 1 — add a bit, don't replace the mode</summary>

`os.stat(path).st_mode` gives the current permission bits. To *add* the
owner-execute bit without wiping the others, OR it in: `mode | stat.S_IXUSR`, then
`os.chmod(path, that)`. Replacing the mode outright (e.g. `os.chmod(path, 0o755)`)
would work for the test but throws away whatever perms were there — OR-ing is the
habit to build.
</details>

<details><summary>Hint 2 — the idempotence trap</summary>

There's a constraint the examples don't spell out: calling `make_executable`
**twice must not stack two shebang lines.** Read the file first; only prepend the
shebang if it doesn't already start with `#!`. (Deciding what to do if it starts
with a *different* `#!` line is your call — the judge only requires that a file you
already made executable stays single-shebang'd.)
</details>

## Run the judge

```bash
python3 -m pytest k9b-shebang
```
