# Topic: Building Command-Line Tools in Python — I/O, CLIs, Packaging & Executables

> This chapter teaches the four skills that turn a Python *script* into a **command-line tool other people can run**: talking to the outside world through streams and files (I/O), accepting arguments and flags like a real Unix utility (CLI), turning your code into an installable package (packaging with `uv`), and shipping it as a standalone executable. It is written for someone who can already write Python functions and loops but has never built a `.py` file that behaves like `grep`, `cat`, or `jq`. You are training on [codingchallenges.fyi](https://codingchallenges.fyi), and challenge 01 (Build Your Own `wc`) is where you'll *apply* all of this — so this chapter deliberately practices on **adjacent tools** (a stream shouter, a hex peeker, a CSV cutter, a note manager) and **never implements `wc`**. The `wc` code stays yours.

## Prerequisites

- Comfortable writing Python functions, loops, `if`/`else`, and using the standard library (`open`, `print`, list/dict).
- Can run `python3 script.py` from a terminal and read a traceback.
- Have `uv` installed (`uv --version` works) — this repo already uses it.
- **None** of: argument parsing, encodings, `pyproject.toml`, entry points, or packaging. That's what we're here for.

## Learning Objectives

By the end of this chapter you should be able to:

- **Trace** a byte from the keyboard or a file, through your program's `stdin`/`stdout`/`stderr`, to the terminal — and set a process **exit code** that a shell (`&&`, `||`) will respect.
- **Choose** the correct `open()` mode and encoding for a task, and **explain** the difference between text mode (`str`) and binary mode (`bytes`) well enough to predict when a program will crash on non-ASCII input.
- **Read a 10 GB file** in constant memory by iterating or chunking, and use `pathlib` instead of string path-munging.
- **Parse** command-line arguments two ways — by hand from `sys.argv`, and with `argparse` — and design a flag interface (positionals, options, subcommands) that behaves like a standard Unix tool.
- **Write** a `pyproject.toml` from scratch that declares a build backend, a `src/` layout, and a **console-script entry point**, and explain what `name = "pkg.module:func"` resolves to at runtime.
- **Wire** a package into a `uv` workspace as a member, install it editable, and run its command with `uv run`.
- **Ship** a tool four ways — console script, `python -m`, a zipapp `.pyz`, and `uv tool install` — and pick the right one for a given audience.

## Roadmap

**Part A — I/O: how a program talks to the world** (Phases 1–3)
**Part B — CLI: how a program takes orders** (Phases 4–5)
**Part C — Packaging: how a program becomes installable** (Phases 6–8)
**Part D — Executables: how a program gets shipped** (Phase 9)

| Phase | Title | What you'll be able to do | File |
|-------|-------|---------------------------|------|
| 1 | Streams & exit codes | Route data through `stdin`/`stdout`/`stderr`; set exit codes a shell respects | [`01-streams.md`](01-streams.md) |
| 2 | Files: modes, text vs binary, encodings | Pick the right `open()` mode/encoding; predict `UnicodeDecodeError` before it happens | [`02-files.md`](02-files.md) |
| 3 | `pathlib` & large files | Read huge files in constant memory; manipulate paths without string hacks | [`03-pathlib-and-scale.md`](03-pathlib-and-scale.md) |
| 4 | `argv` & the CLI contract | Parse args by hand; honour the exit-code/stderr contract of a Unix filter | [`04-argv.md`](04-argv.md) |
| 5 | `argparse` | Build positionals, options, flags, and subcommands the standard way | [`05-argparse.md`](05-argparse.md) |
| 6 | `pyproject.toml` & the `src` layout | Author a build-backend + project-metadata file; lay out a package | [`06-pyproject.md`](06-pyproject.md) |
| 7 | Entry points & `python -m` | Explain and reproduce what a console script resolves to at runtime | [`07-entry-points.md`](07-entry-points.md) |
| 8 | `uv` workspaces | Add a package as a workspace member; install editable; `uv run` it | [`08-uv-workspaces.md`](08-uv-workspaces.md) |
| 9 | Shipping executables | Bundle a tool as a zipapp, a shebang script, or a `uv tool` install | [`09-executables.md`](09-executables.md) |

## How to use this chapter

Read the phases in order — Part A is the foundation the CLI phases stand on, and packaging only makes sense once you have a tool worth packaging. Each phase opens with a hook and a one-line "assumes", teaches each idea in four layers (**intuition → worked example → diagram → real code**), drops **Quick checks** mid-phase (answer hidden in a `<details>` — predict *before* you open it), and ends with **exercises** plus a pointer to that phase's runnable practice.

**Do the practice.** Reading about `argparse` teaches you nothing; a green judge does. Every phase ships katas (guided, LeetCode-style) and at least one challenge (a harder scenario with minimal scaffolding). Run them from the chapter's `practice/` directory:

```bash
cd chapters/python-cli-tools/practice
python3 -m pytest k1a-shout            # one kata's judge
python3 -m pytest                      # every judge in the ladder
```

The stub is shipped **failing on purpose**. You make it pass. Read `solution/` only *after* your judge is green — that's the etiquette that makes the practice work. Each phase ends with a **Gate**: don't start the next phase until this one's `k*`/`c*` judges are green and the self-check boxes are ticked.

*(These practice tools intentionally avoid `wc`. Byte/line/word counting is your challenge-01 work; implementing it here would spoil it. The skills transfer completely — a hex dumper and a CSV cutter exercise the same I/O and argument-parsing muscles.)*

**Editor note:** this chapter renders in VS Code and on GitHub as-is (images resolve file-relative). If you open it in a JetBrains IDE and images show as broken icons, add `chapters/` as a content root.

## PRACTICE MAP

Difficulty: **E**asy · **M**edium · **H**ard · **S**tretch. Katas (`kNN…`) are guided; challenges (`cNN…`) are stretch scenarios with judge-only feedback; projects (`pNN…`) combine a Part's phases. Katas are listed in the order the phase *introduces* their concepts, which usually — but not always (phases 7 and 9) — matches ascending difficulty; do them in listed order regardless.

| Phase | Katas | Challenge | Project | Gate |
|-------|-------|-----------|---------|------|
| 1 — Streams | [`k1a-shout`](practice/k1a-shout/) (E) · [`k1b-teeish`](practice/k1b-teeish/) (M) | [`c1-errcat`](practice/c1-errcat/) (H) | — | **Gate 1** |
| 2 — Files | [`k2a-reencode`](practice/k2a-reencode/) (M) · [`k2b-hexpeek`](practice/k2b-hexpeek/) (M) | [`c2-safewrite`](practice/c2-safewrite/) (H) | — | **Gate 2** |
| 3 — pathlib/scale | [`k3a-fhead`](practice/k3a-fhead/) (E) · [`k3b-ftail`](practice/k3b-ftail/) (H) | [`c3-chunkcopy`](practice/c3-chunkcopy/) (H) | [`p03-linetool`](practice/p03-linetool/) | **Gate 3** |
| 4 — argv | [`k4a-argvecho`](practice/k4a-argvecho/) (E) · [`k4b-manualflags`](practice/k4b-manualflags/) (M) | [`c4-checkrun`](practice/c4-checkrun/) (H) | — | **Gate 4** |
| 5 — argparse | [`k5a-greet`](practice/k5a-greet/) (E) · [`k5b-csvcut`](practice/k5b-csvcut/) (M) · [`k5c-notectl`](practice/k5c-notectl/) (H) | [`c5-jsonpp`](practice/c5-jsonpp/) (H) | [`p05-taskcli`](practice/p05-taskcli/) | **Gate 5** |
| 6 — pyproject | [`k6a-writepyproject`](practice/k6a-writepyproject/) (E) · [`k6b-srclayout`](practice/k6b-srclayout/) (M) | [`c6-pyprojectlint`](practice/c6-pyprojectlint/) (H) | — | **Gate 6** |
| 7 — entry points | [`k7a-resolveentry`](practice/k7a-resolveentry/) (M) · [`k7b-dashm`](practice/k7b-dashm/) (E) | [`c7-entryshim`](practice/c7-entryshim/) (H) | — | **Gate 7** |
| 8 — uv workspaces | [`k8a-ismember`](practice/k8a-ismember/) (E) · [`k8b-wireworkspace`](practice/k8b-wireworkspace/) (M) | [`c8-mkmember`](practice/c8-mkmember/) (S) | [`p08-packagetaskcli`](practice/p08-packagetaskcli/) | **Gate 8** |
| 9 — executables | [`k9a-zipapp`](practice/k9a-zipapp/) (M) · [`k9b-shebang`](practice/k9b-shebang/) (E) | [`c9-shipit`](practice/c9-shipit/) (S) | [`capstone-peek`](practice/capstone-peek/) | **Gate 9** |

**Totals:** 19 katas · 9 challenges · 3 projects · 1 capstone (32 runnable items). The capstone (`peek`) is a real file-inspection tool that reads files (Part A), parses flags (Part B), is packaged (Part C), and ships as an executable (Part D) — the whole chapter in one artifact.

## The running cast (adjacent tools, never `wc`)

Each tool is small, real, and exercises the phase's skill:

| Tool | What it does | Phase |
|------|--------------|-------|
| `shout` | Uppercase a stream | 1 |
| `teeish` | Copy stdin to stdout *and* a file (like `tee`) | 1 |
| `errcat` | `cat` that reports missing files on stderr with a real exit code | 1 |
| `reencode` | Convert a file between encodings (e.g. UTF-16 → UTF-8) | 2 |
| `hexpeek` | Hex-dump the first N bytes of a file | 2 |
| `safewrite` | Write a file atomically (temp + rename) | 2 |
| `fhead` / `ftail` | First / last N lines of a file | 3 |
| `chunkcopy` | Copy a huge file in fixed-size chunks | 3 |
| `csvcut` | Print selected columns of a CSV | 5 |
| `notectl` | A note manager with `add`/`list`/`done` subcommands | 5, 8 |
| `peek` | **Capstone:** inspect any file — size, type guess, head — packaged & shipped | 9 |

## Sources

- **Primary:** Python standard-library docs — [`io`](https://docs.python.org/3/library/io.html), [`sys`](https://docs.python.org/3/library/sys.html), [`argparse`](https://docs.python.org/3/library/argparse.html), [`pathlib`](https://docs.python.org/3/library/pathlib.html), [`zipapp`](https://docs.python.org/3/library/zipapp.html) — *general knowledge, cross-checked against the docs; verify API details against your installed Python 3.12 before relying.*
- **Packaging:** [Python Packaging User Guide](https://packaging.python.org/), [`pyproject.toml` spec (PEP 621)](https://peps.python.org/pep-0621/), [`uv` docs](https://docs.astral.sh/uv/) — *general knowledge; `uv` moves fast, verify commands against `uv --version` (repo has 0.9.26).*
- **Repo-grounded:** `challenges/01-wc/pyproject.toml` (hatchling backend + `[project.scripts] ccwc = "ccwc.cli:main"`), root `pyproject.toml` (`[tool.uv.workspace] members = ["challenges/*"]`, `[tool.uv.sources]`, `package = false`), `CLAUDE.md`. These are cited directly in Part C.
- **Last synced against code @ `827e74c`** (2026-07-20). If the repo's packaging setup has changed since, re-verify Part C's citations.

## Self-Assessment Checklist

<!-- One box per Learning Objective; tick when you can do it without notes. -->
- [ ] I can trace a byte from `stdin` to `stdout`/`stderr` and set an exit code that `cmd && next` respects.
- [ ] I can pick the right `open()` mode + encoding, and predict when text mode will raise `UnicodeDecodeError`.
- [ ] I can process a file far larger than RAM in constant memory, using `pathlib` for paths.
- [ ] I can parse args both from raw `sys.argv` and with `argparse`, including flags, options, and subcommands.
- [ ] I can write a `pyproject.toml` with a build backend, `src` layout, and a console-script entry point from memory.
- [ ] I can explain what `pkg.module:func` resolves to and reproduce the resolution with `importlib`.
- [ ] I can add a package to a `uv` workspace and run its command with `uv run`.
- [ ] I can ship a tool as a console script, a `python -m` module, a zipapp, and a `uv tool` install, and choose between them.
