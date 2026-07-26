# Phase 9 — Shipping executables

> **In one line:** turn your packaged tool into something *someone else can run* — a global command, a single `.pyz` file, a `chmod +x` script, or a frozen binary — and pick by what the **target machine** already has. **Assumes:** phases 6–8 (a `pyproject.toml` with a console-script entry point, `python -m yourpkg`, and a `uv` workspace you can `uv run`).

You've done the hard part. Over Part C you turned a loose script into a real package with a `pyproject.toml`, an entry point that resolves `taskcli = "taskcli.cli:main"`, and a `uv` workspace, so `uv run taskcli` works beautifully — **on your machine, inside this project.**

Now a teammate pings you: *"cool tool, how do I run it?"* You can't say "clone my repo, install uv, sync the workspace, then `uv run taskcli`" — that's five steps and a toolchain. They just want to type `taskcli`. Or they're on a locked-down laptop with **no Python at all**. Or CI needs a single artifact a hundred boxes download and run. "Shipping" is answering one question honestly: **what does the target machine already have, and how much are you willing to carry to it?** This phase walks that spectrum — from "assumes a full Python dev setup" to "assumes literally nothing" — and hands you a decision table so you never guess.

![Four shipping lanes scored on what the target needs — a console script assumes a Python env, a frozen exe assumes nothing but pays for it in size. Pick the highest lane the target can support.](assets/figures/fig-9-shipping-options.png)

## 9.1 Console scripts, for real this time (`uv tool install`, `pipx`)

**Intuition.** In phase 7 you learned that after `uv sync` or `pip install .`, the installer (uv/pip) writes a tiny launcher onto the environment's `PATH` — so `taskcli` runs `taskcli.cli:main`. That's the *console script*. The catch you might not have noticed: that launcher lives inside **one specific virtual environment**. Deactivate the venv and `taskcli` vanishes. It's on your PATH the way a houseguest is in your house — only while they're staying.

For "I want to type my command anywhere, forever," you want the tool installed **globally but isolated**: its own hidden virtualenv, with just a launcher symlinked onto your real PATH. That's exactly what `uv tool install` (and the older `pipx`) do.

**Worked example.** From the directory holding your `pyproject.toml`:

```console
$ uv tool install .
Resolved 1 package ...
Installed 1 executable: taskcli
$ cd ~          # anywhere at all — we've left the project
$ taskcli add "ship the thing"
added task #1
```

`uv tool install .` built your package, made it a dedicated isolated environment under `~/.local/share/uv/tools/`, and put a `taskcli` launcher on your PATH (`~/.local/bin`). Its dependencies live in *its own* environment and can't collide with anything else. For a one-off, `uvx taskcli` (alias for `uv tool run`) fetches, caches, and runs a published tool with no persistent install — the idea `pipx run` pioneered. The pre-`uv` equivalent is **`pipx install .`**; `uv tool` is just the faster, same-shaped successor.

**When this is the answer:** your audience are **Python people** — they have a Python, they're fluent in `pip`/`uv`, and they'd rather `uv tool install yourtool` than download a mystery binary. This is the **recommended default** for distributing a Python CLI; it's how `ruff`, `httpie`, and `black` tell you to install them.

| You want... | Command | What lands on PATH |
|---|---|---|
| It in *this* project's env | `uv sync` (entry point from phase 7) | launcher, only inside the venv |
| It **everywhere**, isolated | `uv tool install .` | launcher in `~/.local/bin`, tool in its own env |
| To run it **once**, no install | `uvx taskcli` / `pipx run taskcli` | nothing persistent |
| The older-ecosystem equivalent | `pipx install .` | launcher in `~/.local/bin` |

> **Quick check:** you `uv sync`ed a project and `taskcli` works. Your teammate clones the repo, and `taskcli` is "command not found" even after they `uv sync`. What one thing must they do differently to get it on their PATH globally? <details><summary>Answer</summary>The `uv sync` launcher only exists inside *that project's* `.venv` and only while it's active — running `uv run taskcli` would find it, but a bare `taskcli` won't. To get a persistent global command they run **`uv tool install .`** (or `pipx install .`), which installs the tool into its own isolated environment and symlinks the launcher into `~/.local/bin`, which is on their PATH regardless of which project or venv is active.</details>

## 9.2 The zero-build option: `python -m yourpkg` (recap)

**Intuition.** The lightest possible "ship" is *don't build anything*. If someone has your package directory and a Python, they can already run it — no install, no `pip`, no PATH surgery — with `python -m yourpkg`. You met this in phase 7: `-m` finds the package on `sys.path` and runs its `__main__.py`. It's the escape hatch that always works when an install is overkill or forbidden.

**Worked example.** You email a colleague a zipped `src/` folder. They unzip and:

```console
$ cd src
$ python -m taskcli add "review the PR"
added task #1
```

No entry point needed to *exist on PATH*, no build backend invoked. The cost: they have to be in the right directory (or have the package on `PYTHONPATH`), and they type `python -m taskcli` rather than a clean `taskcli`. It's perfect for **scripts within a project** and for "just run it once to check something." It is the baseline every other option improves on.

## 9.3 Zipapps: one stdlib file, no install (`.pyz`)

**Intuition.** Here's the trick that feels like magic the first time: **a ZIP file with a `__main__.py` at its root is directly executable by Python.** Point `python` at the zip and it runs that `__main__.py`, importing the rest of the archive as if it were on the path. Bundle your whole package into one such zip, name the file `.pyz`, and you have a **single-file tool** — no install, no `pip`, pure standard library to build. The mental model: *a `.pyz` is your `src/` folder zipped up, with a `__main__.py` Python knows how to launch.* The stdlib module that builds one is [`zipapp`](https://docs.python.org/3/library/zipapp.html) — and you don't even hand-write the `__main__.py`: give `zipapp` an entry spec and it *generates* one.

**Worked example.** Take the phase-5/phase-8 `taskcli` package and bundle it:

```console
$ python -m zipapp src/taskcli -m "cli:main" -o taskcli.pyz
$ python taskcli.pyz add "bundle me"
added task #1
```

What just happened, precisely (verified on Python 3.12):

- `zipapp` zipped everything under `src/taskcli/` into `taskcli.pyz`.
- Because you passed `-m "cli:main"`, it *wrote a `__main__.py`* into the archive whose entire body is `import cli` then `cli.main()`. (You give it `module:function` **relative to the archive root**; since we archived the `taskcli` dir itself, `cli.py` sits at the root, so the spec is `cli:main`, not `taskcli.cli:main`.)
- `python taskcli.pyz` executes that generated `__main__.py`.

Peek inside — it's just a zip:

```console
$ python -c "import zipfile; print(zipfile.ZipFile('taskcli.pyz').namelist())"
['__init__.py', 'cli.py', 'store.py', '__main__.py']
```

Now make it run *without* typing `python`. A shebang plus the execute bit turns the `.pyz` into a command:

```console
$ python -m zipapp src/taskcli -m "cli:main" -p "/usr/bin/env python3" -o taskcli.pyz
$ chmod +x taskcli.pyz
$ ./taskcli.pyz add "look ma, no python prefix"
added task #1
```

The `-p` (interpreter) flag prepends `#!/usr/bin/env python3` to the front of the zip. Zip readers ignore leading bytes, so the file is *both* a valid shebang script *and* a valid zip — the OS reads the shebang and hands the file to `python3`, which reads it as a zipapp. One file does both jobs.

![A directory of code plus a generated __main__.py goes through `python -m zipapp` and comes out as one taskcli.pyz — a zip carrying a shebang line — that runs on any machine with Python. One file, stdlib-only, no install.](assets/figures/fig-9-zipapp-build.png)

**The honest limitations.** A `.pyz` still **needs a Python on the target** — it's your *code* in one file, not the interpreter. And it bundles cleanly only for **pure-Python** dependencies: a dependency with a compiled C extension (`numpy`, `pydantic`'s core, anything with a `.so`/`.pyd`) generally can't just be zipped and imported, because the OS can't `dlopen` a shared library that lives inside a zip. For the stdlib-only tools in this chapter, that's a non-issue — which is exactly why zipapp is the sweet spot for them.

> **Quick check:** you build `taskcli.pyz` with `-p "/usr/bin/env python3"` and `chmod +x`. What does the target machine need for `./taskcli.pyz` to run — and what does it *not* need? <details><summary>Answer</summary>It needs a **`python3` on its PATH** (so the shebang resolves) and nothing else for a pure-stdlib tool — no `pip`, no install, no copy of your repo, no virtualenv. It does **not** need `uv`, `pip`, your `pyproject.toml`, or an internet connection. What it can't handle is a dependency with a compiled C extension bundled inside the zip — that's the wall where you graduate to a freezer (9.5).</details>

## 9.4 Shebang single-file scripts (and PEP 723)

**Intuition.** If your whole tool is *one `.py` file* with no package structure, you don't need zipapp at all. Two lines of Unix convention make a `.py` a command: a **shebang** (`#!/usr/bin/env python3`) as the first line tells the kernel which interpreter to feed the file to, and the **execute bit** (`chmod +x`) tells the shell it's allowed to run it. Then `./tool.py` — or rename it `./tool` — Just Works.

**Worked example.**

```console
$ head -1 hello.py
#!/usr/bin/env python3
$ chmod +x hello.py
$ ./hello.py
hello from a plain script
```

`/usr/bin/env python3` is the portable form: rather than hard-code `/usr/bin/python3` (which differs across machines and misses virtualenvs), `env` looks up `python3` on the user's PATH. That's the line the `k9b-shebang` kata makes you write programmatically.

**The modern twist — PEP 723 inline metadata.** What about a single-file script that needs a *dependency*? Python 3.12+ and `uv` read an inline metadata block: declare dependencies in a comment at the top, and `uv run` builds a throwaway environment for them on the fly.

```python
# /// script
# requires-python = ">=3.12"
# dependencies = ["rich"]
# ///
import rich
rich.print("[bold green]styled output, zero setup[/]")
```

```console
$ uv run styled.py     # uv reads the block, installs rich into a temp env, runs it
styled output, zero setup
```

No `pyproject.toml`, no venv you manage, no `pip install`. For a single-file tool you want to hand someone (who has `uv`), this is the slickest option going — the dependencies travel *inside the script*.

## 9.5 Freezers: when the target has no Python (`PyInstaller`, `shiv`, `pex`)

**Intuition.** Every option so far assumed a Python on the target. What if there isn't one — a non-technical user on a fresh laptop, a minimal container, a locked-down box? Then you must **carry the interpreter with you.** A *freezer* bundles the Python interpreter **plus** your code **plus** every dependency into one native artifact the OS runs directly. No Python required on the target, because you brought one.

**The landscape, honestly:**

- **PyInstaller** — the "no Python at all" answer. Produces a native executable (`taskcli.exe` on Windows, a Mach-O binary on macOS, an ELF binary on Linux) that embeds a Python and your code. The user double-clicks or runs `./taskcli`; they never know Python is involved.
- **shiv** and **pex** — build *fat zipapps*: like `9.3`'s `.pyz`, but they **vendor your dependencies** (including compiled ones) into the archive and unpack a cache on first run. Still need a Python on the target, but they solve zipapp's "pure-Python-only" limitation. A middle tier.

**The trade-offs — don't over-promise a "tiny exe":**

- **Size.** A frozen exe is tens of megabytes minimum — you shipped a whole Python. There is no "tiny" here.
- **Platform-specific.** You **build on (and for) the target OS**. A macOS build won't run on Windows; a Linux build won't run on macOS. Cross-compiling is painful; the norm is a CI matrix that builds one artifact per OS.
- **Slower startup.** The exe unpacks/bootstraps an interpreter before your `main()` runs — noticeable versus a bare `python script.py`.

This isn't a freezer tutorial — it's a signpost. When you genuinely need "runs on a machine with no Python," reach for PyInstaller (or shiv/pex if the target *does* have Python but needs vendored deps), read *their* docs, and budget for the size and the per-OS build. For everything else in this chapter, a console script or a `.pyz` is lighter and honest.

> **Quick check:** what does a zipapp `.pyz` need on the target machine that a PyInstaller executable does *not*? <details><summary>Answer</summary>A **Python interpreter installed on the target**. The `.pyz` contains only your code (as a zip); it relies on the target's `python3` to run it. A PyInstaller exe *embeds* an interpreter, so it needs no Python on the target at all — that independence is exactly what you pay for in artifact size (tens of MB) and in building a separate binary per operating system.</details>

## 9.6 Choosing — a decision table

There's no "best" — there's "right for this target." Walk down until a row's assumption matches your audience, and stop:

| Your audience / target | Ship it as | Why |
|---|---|---|
| **Python developers** (have `uv`/`pip`) | `uv tool install .` / console script (or `pipx`) | One command, clean `taskcli`, isolated. The default. |
| A **teammate who has Python**, no install wanted | a zipapp `.pyz`, or "run `python -m yourpkg`" | Single file (or zero build); no PATH changes. Stdlib/pure-Python deps only. |
| A **script within your own project** | `python -m yourpkg` / a shebang `.py` | Zero build; it already runs. |
| A single file with a couple of deps, for a `uv` user | PEP 723 script + `uv run` | Deps travel inside the file; nothing to install. |
| **End users with no Python** (fresh laptop) | a frozen exe (PyInstaller) | Carries the interpreter. Big, per-OS, but self-contained. |
| Has Python but needs **compiled deps** in one file | shiv / pex fat zipapp | Vendors C-extension deps a plain `.pyz` can't. |

**The cross-platform caveat, once, loudly:** the moment you *freeze* (PyInstaller/shiv/pex), the artifact is **OS-specific — you build one per target OS.** The lighter lanes dodge this: a `.pyz` or a console script is just Python source, so it runs anywhere the target's own Python runs. Portability is another thing you buy back by staying in the higher lanes.

## Exercises

**E9.1 — Pick the lane for three targets (reader-solved).** For each, name the shipping method from 9.6 and one sentence of why:
(a) a **teammate** who already develops in Python and has `uv`;
(b) a **data scientist** who lives in Jupyter and just wants to `import`/run your helper occasionally;
(c) a **non-technical user** on a brand-new laptop with no Python installed.

<details><summary>Answer</summary>

**(a) Teammate with `uv` → `uv tool install .` (console script).** They have the toolchain; one command gives them a clean, isolated global `taskcli`. This is the recommended default for distributing a Python CLI to Python users. (`pipx install .` is the equivalent if they're on pipx.)

**(b) Data scientist in Jupyter → `python -m yourpkg` (or `uvx`/PEP 723 for a single file).** They already have a Python and a package manager; the lightest thing that works is no build at all — hand them the package and let them `python -m yourpkg`, or `import` it in a notebook. If it's a one-file helper with a dependency, a PEP 723 script run via `uv run` keeps its deps self-contained. No need to freeze anything — they *have* Python.

**(c) Non-technical user, no Python → a frozen executable (PyInstaller).** This is the one target that can't run any of the lighter lanes, because they have no interpreter. PyInstaller bundles the interpreter + your code into a native binary they can run by double-clicking. Accept the costs: it's tens of MB, and you must build a **separate** binary on/for their OS (a macOS build won't run on their Windows laptop).

The through-line: **you climbed the table only as far as the target forced you to.** Every step down assumes less about the machine and costs more to carry.
</details>

**E9.2 — Build and run a real zipapp (hands-on).** In a terminal, take any package with a `main()` — the phase-5 `taskcli`, or a two-file toy package you make now — and ship it as a single file:

```console
$ python -m zipapp src/taskcli -m "cli:main" -p "/usr/bin/env python3" -o taskcli.pyz
$ chmod +x taskcli.pyz
$ ./taskcli.pyz --help
$ python -c "import zipfile; print(zipfile.ZipFile('taskcli.pyz').namelist())"
```

Confirm three things with your own eyes: the `.pyz` runs (`./taskcli.pyz` and `python taskcli.pyz` both work), `zipfile` lists a `__main__.py` you never wrote (zipapp generated it), and moving the file to `/tmp` and running it there still works — because a zipapp carries all your code, it doesn't care about the current directory. That last point is the whole value proposition of "single file."

**Practice:** now do the two katas [`practice/k9a-zipapp/`](practice/k9a-zipapp/) (build a `.pyz` programmatically with `zipapp.create_archive`) and [`practice/k9b-shebang/`](practice/k9b-shebang/) (make a script executable, idempotently), then the challenge [`practice/c9-shipit/`](practice/c9-shipit/) (a release helper that chooses the mechanism for a requested audience). Then — the finale — the **capstone** [`practice/capstone-peek/`](practice/capstone-peek/): `peek`, a real file-inspection CLI that uses **every** Part of this chapter at once. See the PRACTICE MAP in the [roadmap](roadmap.md).

> **Gate 9** — all `practice/k9*` and `practice/c9*` judges green, **and the `capstone-peek` acceptance suite green**, self-checks ticked. This is the last gate — clearing it means the whole chapter's skills are in your fingers.

## You made it

That's the chapter. Trace back what you can now do: a byte flows from a keyboard or a file, through your program's `stdin`/`stdout`/`stderr`, out to a pipe or a redirect, and your program sets an **exit code** the shell respects (Part A). It reads files in the right mode and encoding, and streams a file bigger than RAM without slurping it (Part A). It takes orders from `argv` — by hand and with `argparse` — honouring the Unix contract of stdout-for-data, stderr-for-errors, exit-2-for-usage (Part B). It's a real installable **package** with a `pyproject.toml`, an entry point, and a spot in a `uv` workspace (Part C). And now it **ships** — as a console script, a `python -m` module, a single `.pyz`, or a frozen binary — chosen by what the target has (Part D).

Which means you now have **every tool the `wc` challenge needs**: streams and exit codes, files and encodings, `argv`/`argparse`, packaging, and a way to ship the result. This chapter never implemented `wc` on purpose — that code stays yours. But `ccwc` reads from stdin or files (Part A), takes `-c`/`-l`/`-w`/`-m` flags and a filename (Part B), lives in `challenges/01-wc/` as a packaged workspace member with a `ccwc` console script (Part C), and could be shipped as a `.pyz` the day you want to hand it to someone (Part D). Go build it. You're ready.
