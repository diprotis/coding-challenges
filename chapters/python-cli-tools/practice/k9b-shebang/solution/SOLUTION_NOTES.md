# Notes — `shebang`

## The idiom

Two moves: prepend a shebang (guarded, so it's idempotent), then OR in the
execute bit.

```python
if not content.startswith("#!"):
    content = f"#!{interpreter}\n" + content
    # ...write it back...

mode = os.stat(path).st_mode
os.chmod(path, mode | stat.S_IXUSR)
```

## Why each piece

- **`#!/usr/bin/env python3`** — the *shebang* (from "hash-bang"). When you run
  `./tool.py`, the kernel reads the first line, sees `#!`, and executes the named
  interpreter with the file as its argument. Using `/usr/bin/env python3` instead
  of a hard path lets `env` find whichever `python3` is first on the user's PATH —
  which is why it's the portable form (it picks up virtualenvs and non-standard
  install locations).

- **`mode | stat.S_IXUSR`** — `os.stat(path).st_mode` is the current permission
  bits; `stat.S_IXUSR` is the single bit meaning "owner may execute" (`0o100`).
  OR-ing *adds* that bit and leaves read/write untouched. Contrast
  `os.chmod(path, 0o755)`, which would pass the test but blow away whatever
  permissions existed. Additive is the safe habit. (Real `chmod +x` also sets the
  group/other execute bits, `S_IXGRP | S_IXOTH`; owner-execute is enough here.)

- **The idempotence guard** — the `if not content.startswith("#!")` check is the
  part the examples don't advertise. A build step runs on every commit; without
  the guard you'd accumulate `#!...` lines and eventually the *second* line
  (`#!/usr/bin/env python3` again) would be treated as code and error out. Making
  side-effecting build steps safe to re-run is a general discipline, not a
  shebang quirk.

## How it maps to a real tool

This is `chmod +x` plus the shebang convention every Unix script relies on — it's
what makes `git`, `pip`, and the launcher that `uv tool install` drops on your PATH
run as bare commands. It's also the *manual* version of `zipapp`'s `-p` /
`interpreter=` flag: that flag prepends a shebang to a `.pyz` so `./tool.pyz` runs
without typing `python`. Same trick, applied to a zip instead of a `.py`.
