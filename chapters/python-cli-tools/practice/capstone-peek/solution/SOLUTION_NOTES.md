# Notes — `peek` (the capstone)

`peek` is deliberately the whole chapter in one artifact. Here's the map from each
feature back to the Part that taught it, then the **real commands** to ship it.

## Feature → Part / phase map

| Feature in `peek` | Part / phase | The idea |
|---|---|---|
| Reads a capped **sample** (`read(SAMPLE_CAP)`), not the whole file | **A** / 3 | Process a file bigger than RAM in constant memory — never slurp. |
| `path.stat().st_size` for the size, without reading the bytes | **A** / 3 | `pathlib`; a cheap stat gives an honest size while the read stays lazy. |
| No FILE → reads `sys.stdin.buffer`; report on stdout | **A** / 1 | The filter default: stdin is the work, stdout is the answer. |
| Missing file → diagnostic on **stderr**, `return 1` | **A** / 1 | stderr is for commentary; a non-zero exit lets `peek f && next` short-circuit. |
| Text vs binary via NUL byte / incremental UTF-8 decode | **A** / 2 | Text vs bytes and when decoding fails — a Phase-2 concern, made a feature. |
| `hex_preview` (offset / hex / ASCII) | **A** / 2 | The `hexpeek` muscle: show bytes when text would be meaningless. |
| `build_parser()`: positional `file` (`nargs="?"`), `-n/--lines type=int`, `--hex` | **B** / 5 | `argparse` positionals, typed options, and store-true flags. |
| Bad usage → exit **2**; `-h` → exit **0** | **B** / 4–5 | The Unix exit-code contract; argparse gives 2-on-misuse for free. |
| `main(argv=None)` returning an int; `raise SystemExit(main())` guard | **C** / 7 | The console-script shape: `argv` defaults to `sys.argv[1:]`; return, don't `sys.exit`. |
| `inspect` split out from `main` | **B/C** | Pure logic is testable with `StringIO`/`tmp_path`; plumbing stays thin. |
| Designed to ship 3 ways (below) | **D** / 9 | Console script / `python -m` / `.pyz`. |

## The design choice that makes it testable

The single most important structural decision: **`inspect()` takes a path *or* an
open stream and returns a string; `main()` does all the I/O and exit-code work.**
That split is why the acceptance suite can drive the logic with `io.StringIO`,
`io.BytesIO`, and `tmp_path` files and check plain return values — no terminal, no
pipes — while a handful of `main([...])` tests cover the CLI contract (stdout,
stderr, exit codes) with `capsys` and a monkeypatched `sys.stdin`. Packaging and
zipapp can't be unit-tested cleanly, so we test the logic and *document* the ship.

## The kind-detection subtlety

`looks_binary` doesn't just `sample.decode("utf-8")` in a `try`. If the capped read
lands in the middle of a multi-byte character (half an `é`), a plain decode raises
`UnicodeDecodeError` and we'd mislabel a text file as binary. The fix is an
**incremental decoder with `final=False`**, which buffers a partial trailing
sequence instead of erroring — so only genuinely non-UTF-8 bytes flip it to binary.
That's the difference between a toy and a tool.

## Shipping it — the real commands (Part D)

All three assume the package laid out as `src/peek/` with `cli.py` (this file,
holding `main`), an `__init__.py`, and a `__main__.py` containing
`from peek.cli import main` then `raise SystemExit(main())`. The `pyproject.toml`
declares the console script:

```toml
[project.scripts]
peek = "peek.cli:main"
```

**(a) Install it globally as a command — `uv tool install`.** The best answer for
"I want to type `peek` anywhere." (Verified on uv 0.9.x / Python 3.12.)

```console
$ uv tool install .
Installed 1 executable: peek
$ cd ~ && peek -n 3 /etc/hosts        # works anywhere; isolated environment
```

Older-ecosystem equivalent: `pipx install .`. One-off without installing: `uvx peek`.

**(b) Build a single-file `peek.pyz` — stdlib zipapp.** Archive the *parent* `src/`
so the pre-existing `peek/__main__.py` isn't at the archive root (zipapp refuses
`-m` when the source root already has a `__main__.py`), and let zipapp generate the
top-level entry from `peek.cli:main`:

```console
$ python -m zipapp src -m "peek.cli:main" -p "/usr/bin/env python3" -o peek.pyz
$ python peek.pyz -n 3 demo.txt        # runs on any machine with a python3
$ chmod +x peek.pyz && ./peek.pyz -n 3 demo.txt   # shebang: no `python` prefix
```

*Honest caveat:* the `__main__.py` zipapp auto-generates calls `main()` but does
**not** wrap it in `SystemExit`, so the `.pyz` won't propagate `peek`'s numeric exit
code (the stderr diagnostic on a missing file still prints; the process just exits
0). The console script (a) and `python -m peek` (c) *do* propagate it, because both
go through `raise SystemExit(main())`. If you need exit codes from the `.pyz`, ship
a hand-written `__main__.py` at the archive root instead of using `-m`.

**(c) Run it with zero build — `python -m peek`.** Give someone the `src/` dir (or
put it on `PYTHONPATH`); no install needed:

```console
$ PYTHONPATH=src python -m peek -n 3 demo.txt
```

This runs `peek/__main__.py`, whose `raise SystemExit(main())` propagates the exit
code — so `python -m peek missing.txt` exits 1, as the contract demands.

## How it maps to real tools

`peek` is a cousin of `file(1)` (type guess), `head(1)` (first lines), and
`xxd`/`hexdump` (hex preview) rolled into one first-look utility — exactly the kind
of small, sharp CLI this whole chapter was training you to build and ship. And
every skill in it — streams, files-at-scale, `argparse`, an entry point, a way to
ship — is precisely what the `wc` challenge needs. You built the muscles here; go
apply them there.
