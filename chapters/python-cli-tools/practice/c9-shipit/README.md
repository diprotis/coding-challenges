# c9 — `shipit` (challenge)

**Difficulty:** Stretch · **Concepts:** choosing a shipping mechanism, zipapps, `__main__.py` for `python -m`, branching on the target · **Phase:** [09 — Shipping executables](../../09-executables.md)

## The situation

You own the release step for a small team's Python CLIs. Different consumers want
the tool delivered different ways, and you're tired of doing it by hand, so you're
writing `shipit` — one function that, given a package directory and its entry
point, produces the **right artifact for a requested audience** and reports what it
made.

Two audiences to support right now:

- **`"pyz"`** — a colleague on a build box wants a single self-contained file they
  can drop next to a `python3` and run. You build a **zipapp** into `out_dir` and
  hand back where it landed.
- **`"module"`** — someone will keep the package in their project and run it with
  `python -m <pkg>`. For that to work the package needs a `__main__.py`; if it
  doesn't have one, create it from the entry point. You hand back the exact command
  they'll type.

`shipit` returns a dict describing what it produced, so the caller (a CI log, a
release note) can record it:

- for `"pyz"`: `{"kind": "zipapp", "path": "<path to the .pyz>"}`
- for `"module"`: `{"kind": "module", "runcmd": "python -m <pkg>"}`

Derive the package name from the last path component of `source_dir` (so
`.../dist/taskcli` → `taskcli`). Create `out_dir` if it isn't there.

## Required entry point

```python
def shipit(source_dir: str, entry: str, audience: str, out_dir: str) -> dict:
    """Produce a distribution artifact for AUDIENCE; return a dict describing it."""
```

`entry` is a `"module:function"` spec relative to the package (e.g. `"cli:main"`).

## One end-to-end example

```python
# source_dir points at a package "taskcli" containing cli.py with def main(): ...
shipit(source_dir, "cli:main", "pyz", out_dir)
# -> {"kind": "zipapp", "path": ".../out_dir/taskcli.pyz"}
#    and that .pyz exists, is a valid zip, and runs with `python taskcli.pyz`.

shipit(source_dir, "cli:main", "module", out_dir)
# -> {"kind": "module", "runcmd": "python -m taskcli"}
#    and source_dir now has a __main__.py, so `python -m taskcli` works.
```

## Constraints

- Standard library only. Use `zipapp` for the `.pyz`; don't shell out.
- The `.pyz` must be genuinely runnable (a real generated `__main__.py` inside).
- For `"module"`, the `__main__.py` you write must make `python -m <pkg>` actually
  invoke the entry function — think about how an import inside a package resolves.
- Figure out what to do for an audience you don't recognise. The team will thank
  you for failing loudly rather than silently producing nothing.

<details><summary>Hint (only open if stuck)</summary>

Two different `__main__.py` shapes are in play, and they are **not** the same. The
one `zipapp` generates for a `.pyz` imports the module by its bare name (`import
cli`) because the archive root is on the path. The one you write for `python -m
<pkg>` runs *inside the package*, so it needs a **relative** import
(`from .cli import main`) — a bare `import cli` will raise `ModuleNotFoundError`
under `-m`. Build each for its own runtime; don't reuse one for the other.
</details>

## Run the judge

```bash
python3 -m pytest c9-shipit
```
