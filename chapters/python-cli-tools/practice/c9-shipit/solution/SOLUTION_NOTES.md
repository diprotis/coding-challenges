# Notes — `shipit`

## The shape

`shipit` is a dispatch on `audience`, and the whole challenge is that the two
supported audiences need **different** artifacts built two different ways:

```python
pkg = os.path.basename(os.path.normpath(source_dir))   # ".../taskcli" -> "taskcli"
os.makedirs(out_dir, exist_ok=True)

if audience == "pyz":
    target = os.path.join(out_dir, f"{pkg}.pyz")
    zipapp.create_archive(source_dir, target=target, main=entry)
    return {"kind": "zipapp", "path": target}

if audience == "module":
    main_py = os.path.join(source_dir, "__main__.py")
    if not os.path.exists(main_py):
        module, func = entry.split(":")
        with open(main_py, "w", encoding="utf-8") as f:
            f.write(f"from .{module} import {func}\nraise SystemExit({func}())\n")
    return {"kind": "module", "runcmd": f"python -m {pkg}"}

raise ValueError(f"unknown audience: {audience!r}")
```

## The one real trap: two kinds of `__main__.py`

Both artifacts run via a `__main__.py`, but the *import inside it* differs, because
they run in different contexts:

- **The `.pyz`'s `__main__.py`** (which `zipapp` writes for you) uses a **bare
  import**: `import cli; cli.main()`. That works because when Python runs a zipapp,
  the archive root is on `sys.path`, so `cli` is importable by its plain name.

- **The `-m` `__main__.py`** (which you write) runs *inside the package*
  `taskcli`, so it must use a **relative import**: `from .cli import main`. A bare
  `import cli` here raises `ModuleNotFoundError`, because under `python -m taskcli`
  there is no top-level `cli` — only `taskcli.cli`.

Reusing the zipapp-style `import cli` for the `-m` case is the bug the judge's
`test_module_dash_m_actually_runs` catches: it doesn't just check the file exists,
it runs `python -m taskcli` and asserts the entry function fired.

## Two more things the brief only implies

- **Unknown audience → `ValueError`.** The README says "figure out what to do for
  an audience you don't recognise" and "fail loudly rather than silently produce
  nothing." A `ValueError` is the idiomatic Python way to reject a bad argument
  value — the caller gets a clear signal instead of a `None` or a half-built dir.

- **Don't clobber an existing `__main__.py`.** Guard the write with
  `if not os.path.exists(...)`. A package may already ship a hand-tuned entry;
  a release tool that overwrites it would be a nasty surprise. Same idempotence
  instinct as the `k9b-shebang` guard.

## How it maps to a real tool

This is a miniature of what release tooling (`build`, `hatch`, CI publish steps)
does: inspect the request, pick the mechanism, emit the artifact, and report it.
The `python -m zipapp ... -o out.pyz` command and the "add a `__main__.py` so it's
`-m`-runnable" step are both real recipes from Phase 9 — `shipit` just chooses
between them based on who's receiving the tool.
