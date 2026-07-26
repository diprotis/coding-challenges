# Notes — `wireworkspace`

## The idiom

Build the TOML as a **string** and let `tomllib` be the acceptance oracle:

```python
members = sorted(existing_members)
members_block = "[\n" + "".join(f'    "{m}",\n' for m in members) + "]" if members else "[]"
return (
    "...\n"
    "dependencies = [\n"
    f'    "{dist_name}",\n'
    "]\n"
    "[tool.uv.sources]\n"
    f"{dist_name} = {{ workspace = true }}\n"
    ...
)
```

## Why hand-built TOML (and not a library)

The stdlib ships `tomllib` — a **reader** — but no writer (that's the third-party
`tomli-w`). For a snippet this small, emitting the text directly is the honest,
dependency-free move, and it's exactly what a scaffolder does: template a known-shape
file. The judge closes the loop by parsing your output with `tomllib.loads` and asserting
the *semantics*, not the exact bytes — so any well-formed TOML that carries the right keys
passes.

## The two things people get wrong

1. **`{ workspace = true }` is an inline table**, not a string. `tomllib` reads it back as
   the dict `{"workspace": True}`. Write `= true` (TOML lowercase boolean), and the double
   braces in an f-string (`{{ ... }}`) escape to literal braces.
2. **Members must be `sorted(...)`** and none dropped. `sorted` gives a stable, ascending
   order so the emitted file is deterministic no matter what order the scaffolder collected
   members in.

## How it maps to a real tool

This is the "wire the member into the root" half of adding a workspace member — the manual
edit you'd otherwise make to the root `pyproject.toml`. The two lines it centres on,
`dependencies = ["<name>"]` and `[tool.uv.sources] <name> = { workspace = true }`, are the
*what* and the *from where*: the first asks uv to install the dependency, the second
redirects resolution from PyPI to the local workspace member. This repo uses exactly that
pair for `ccwc`. The next challenge, `c8-mkmember`, does this *and* scaffolds the member's
files, patching a real root file in place instead of emitting a fresh one.
