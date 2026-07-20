# Notes — `errcat`

## The shape

```python
exit_code = 0
for path in paths:
    try:
        with open(path, "r", encoding="utf-8") as f:
            stdout.write(f.read())
    except OSError as exc:
        print(f"errcat: {path}: {exc.strerror}", file=stderr)
        exit_code = 1
return exit_code
```

Three design decisions carry the whole challenge:

### 1. `try/except` *inside* the loop, not around it

Wrapping the entire loop in one `try` would abort on the first bad file and drop
every file after it. Putting the `try` around a **single** iteration means one bad
path fails *only itself* — the good fragments before and after still reach stdout.
That's the hidden test (`bad file in the middle`) and it's the difference between a
tool you can trust in a pipeline and one that silently blanks your config.

### 2. `except OSError` — one net for the whole family

`FileNotFoundError`, `PermissionError`, and `IsADirectoryError` are all subclasses of
`OSError`. Catching the base class handles "missing", "unreadable", and "that's a
directory" with one clause — and *doesn't* swallow unrelated bugs like a
`TypeError`. `exc.strerror` gives you the OS's own human-readable phrase (`"No such
file or directory"`), so your diagnostic reads like `cat`'s.

### 3. Two streams, one status

- **stdout** carries data only. If a byte of error text leaked into stdout, the
  caller's `> merged.conf` would embed garbage in the config — so diagnostics go to
  **stderr** via `print(..., file=stderr)`.
- The **return value** is the exit code: `0` iff everything worked, else `1`. Note
  it's `1` even for *two* failures, not `2` — the code is a success/failure status,
  not a count. The convention `1 = general error` is what lets the scenario's
  `errcat ... && deploy` short-circuit: a non-zero code makes the shell skip
  `deploy`, so you never deploy a partial merge.

## Return, don't `sys.exit`

`errcat` *returns* the code; it never calls `sys.exit`. That keeps the function
testable (the judge just reads the return value) and honours a clean split: the pure
logic decides the number, and a thin CLI wrapper turns it into a real process exit:

```python
import sys
raise SystemExit(errcat(sys.argv[1:], sys.stdout, sys.stderr))
```

## How it maps to a real tool

This *is* how `cat` behaves. Try it: `cat exists.txt missing.txt > out` prints
`cat: missing.txt: No such file or directory` to your terminal (not into `out`),
still writes `exists.txt` into `out`, and exits non-zero (`echo $?` shows `1`).
`errcat` is that contract in ~10 lines of Python: resilient per file, honest on
stderr, correct in its exit code.
