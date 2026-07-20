# Phase 7 — Entry points & `python -m`

> **In one line:** a console-script entry point is a *recipe* — `name = "package.module:function"` — that the installer turns into a tiny generated executable which does nothing more than `import`, `getattr`, and call; `python -m` is the other door in, via a package's `__main__.py`. **Assumes:** phase 6 (`pyproject.toml`, the `src/` layout, and the `[project.scripts]` table you wrote for `ccwc`).

You typed `ccwc` into your terminal in Phase 6 and it *ran*. But there is no file called `ccwc` in your `src/` tree — you wrote `cli.py`, not `ccwc`. So what actually happened between pressing Enter and your `main()` running? Something, somewhere, translated the word `ccwc` into "import this module, find that function, call it." That something is not magic. It is a small file the packaging tool *wrote for you* at install time, and by the end of this phase you'll be able to open it, read it, and reproduce every step it takes by hand.

This matters because the moment you understand what `ccwc = "ccwc.cli:main"` resolves to, three things stop being mysterious: why your `main()` should `return` an integer, why `python -m ccwc` works even before you install anything, and why "it runs in my editor but `ccwc: command not found` in the terminal" has an obvious cause.

## 7.1 What a console-script entry point *is*

**Intuition.** In your `challenges/01-wc/pyproject.toml` there is a table:

```toml
[project.scripts]
ccwc = "ccwc.cli:main"
```

(`challenges/01-wc/pyproject.toml`, the `[project.scripts]` block at lines 8–9.) Read that line as a **recipe with a name**. The name on the left (`ccwc`) is the command you want to type. The string on the right is instructions for finding the code to run. You are not writing a script called `ccwc`; you are telling the installer, "when someone types `ccwc`, here's how to find what to run." The installer takes it from there.

What does "takes it from there" mean concretely? It's a two-step handoff, and it's worth getting the actors right — this is the exact thing Phase 7 exists to demystify:

1. **At build time**, the build backend (hatchling, in our case) does *not* write any executable. It only copies your recipe verbatim into the wheel as metadata — a file `ccwc-0.1.0.dist-info/entry_points.txt` containing `[console_scripts]\nccwc = ccwc.cli:main`. (Build the wheel with `uv build --wheel`, unzip it, and you'll find that text file and *no* launcher script.)
2. **At install time** — when you `uv sync` or `pip install` — the **installer** (uv or pip) reads that metadata and **generates a tiny executable**, dropping it into the environment's `bin/` directory, which is on your `PATH`. That generated file is the `ccwc` command.

So the backend records the recipe; the installer cooks it. The generated file's entire job is to import your function and call it — typing `ccwc` on the terminal is therefore *almost exactly* the same as running that generated file with `python`.

**Worked example — the real generated shim.** This is not hypothetical. After `uv sync`, this repo has a real file at `.venv/bin/ccwc`. Here is its actual body verbatim (only the shebang path is shortened):

```python
#!/…/.venv/bin/python
# -*- coding: utf-8 -*-
import sys
from ccwc.cli import main
if __name__ == "__main__":
    if sys.argv[0].endswith("-script.pyw"):
        sys.argv[0] = sys.argv[0][:-11]
    elif sys.argv[0].endswith(".exe"):
        sys.argv[0] = sys.argv[0][:-4]
    sys.exit(main())
```

Look past the middle four lines for a moment — they're Windows boilerplate (they tidy up `sys.argv[0]` when the launcher is a `.exe` or `.pyw`, and do nothing on macOS/Linux). Strip them and the shim is just this:

```python
import sys
from ccwc.cli import main
sys.exit(main())
```

That is the whole trick. The string `"ccwc.cli:main"` turned into `from ccwc.cli import main` and `sys.exit(main())`. The generated file — the **shim** (a thin wrapper whose only job is to forward to the real code) — imports the module `ccwc.cli`, pulls out the name `main`, and calls it inside `sys.exit(...)`. The shebang line on top (`#!/…/python`) is what lets the OS run the file directly when you type `ccwc`, using that specific interpreter.

> **Quick check:** In `ccwc = "ccwc.cli:main"`, what does the `:` split the string into? <details><summary>Answer</summary>Left of the colon is a **module import path** (`ccwc.cli`, an importable dotted module). Right of the colon is an **attribute to look up on that module** (`main`). Recipe = "import the left, then `getattr` the right."</details>

**Diagram.** The whole journey from keystroke to your function:

![The string `ccwc.cli:main` is a recipe: the colon splits it into a module to import (left) and an attribute to getattr (right); the generated shim in .venv/bin does import-then-getattr-then-call, and main()'s return value becomes the exit code.](assets/figures/fig-7-entrypoint-resolution.png)

**Code anchor.** You can prove the shim's two lines resolve to your real function without running `ccwc` at all — this is `importlib` doing by hand what the shim does:

```python
import importlib
module = importlib.import_module("ccwc.cli")   # the left of the colon
main = getattr(module, "main")                 # the right of the colon
print(main)   # <function main at 0x…>  — the real function in src/ccwc/cli.py
```

Run that in this repo (after `uv sync`) and it prints the real `main` defined at `challenges/01-wc/src/ccwc/cli.py`. The shim isn't doing anything you can't do in three lines.

## 7.2 The `module:attr` grammar

**Intuition.** The recipe has a strict little grammar, and it's worth naming the two halves precisely because tools, docs, and error messages all assume you know it:

- **Left of `:`** — an **importable module path**, dotted. `ccwc.cli` means "the `cli` module inside the `ccwc` package." This is exactly what you'd write after `import`. It can be as deep as you like: `pkg.sub.cli`.
- **Right of `:`** — a **dotted attribute lookup** *on that module*. Usually a function (`main`), but it can walk deeper: `mod:Class.method` means "get `Class` off the module, then get `method` off `Class`." Each dot is one more `getattr`.

So `"ccwc.cli:main"` = import `ccwc.cli`, then `getattr(that, "main")`. And `"pkg.cli:app.run"` = import `pkg.cli`, `getattr` → `app`, then `getattr` → `run`.

**Worked example.** Resolve `"os.path:join"` the way the machinery does:

```python
import importlib
mod = importlib.import_module("os.path")   # left: the os.path module
fn = getattr(mod, "join")                  # right: its `join` attribute
fn is os.path.join    # -> True   (it's literally the real function)
fn("a", "b")          # -> "a/b"  (call it to confirm)
```

The colon is the seam between "which module" and "which name inside it." A dotted right side just means more than one `getattr` in a row:

```python
fn = getattr(getattr(importlib.import_module("collections"), "OrderedDict"), "fromkeys")
dict(fn(["x", "y"]))   # -> {"x": None, "y": None}
```

> **Quick check:** For `mytool = "pkg.sub.cli:app.run"`, how many `import_module` calls and how many `getattr` calls happen? <details><summary>Answer</summary>**One** `import_module` (of `pkg.sub.cli`, the whole left side is a single import) and **two** `getattr` calls: `app` off the module, then `run` off `app`.</details>

**Diagram / shape.** The grammar as a table:

| Spec | `import_module(...)` | then `getattr` chain | you get |
|------|---------------------|----------------------|---------|
| `ccwc.cli:main` | `"ccwc.cli"` | `main` | the function `main` |
| `os.path:join` | `"os.path"` | `join` | `os.path.join` |
| `pkg.cli:app.run` | `"pkg.cli"` | `app` → `run` | the bound method `run` |

**Code anchor.** Splitting is `str.partition(":")`, walking is a loop of `getattr`. That five-line function *is* the resolver — and it's your k7a kata:

```python
def resolve_entry(spec: str):
    module_path, _, attr_path = spec.partition(":")   # "ccwc.cli", ":", "main"
    obj = importlib.import_module(module_path)
    for name in attr_path.split("."):                 # walk dotted attrs
        obj = getattr(obj, name)
    return obj
```

## 7.3 `python -m package` — the other door in

**Intuition.** The console script is one way to run your tool. `python -m` is the other, and it needs *no install and no `PATH` entry at all*. The `-m` flag means "run this **module or package by its import path**, not by a file path." Compare the two mental models:

- `python path/to/cli.py` — "find this *file* on disk and run it." Path-based.
- `python -m ccwc` — "find the *package* `ccwc` on `sys.path`, and run it." Import-based.

When you point `-m` at a **package** (not a plain module), Python looks for a file named `__main__.py` inside it and runs *that*. So `python -m ccwc` executes `ccwc/__main__.py`. The `__main__.py` filename is a convention: "this is what to run when someone does `-m` on the package," the packaging equivalent of `if __name__ == "__main__":` but for a whole package.

Why does `-m` matter enough to have its own door? Two reasons:

1. **It uses the current environment's `sys.path` correctly.** `python -m ccwc` finds the `ccwc` installed in *this* venv. No guessing about the working directory.
2. **It sidesteps the "script dir shadows stdlib" trap.** When you run `python some_dir/thing.py`, Python puts `some_dir` at the *front* of `sys.path`. If `some_dir` happens to contain a file named, say, `queue.py` or `tokenize.py`, your file wins over the standard library's — and unrelated imports mysteriously break. `-m` doesn't prepend the script's directory that way, so it avoids the whole class of bug.

**Worked example — the standard `__main__.py`.** To make a package runnable with `-m`, you add one file. Its entire contents are:

```python
# ccwc/__main__.py
from .cli import main
raise SystemExit(main())
```

Two lines. Import `main` from the sibling `cli` module (the leading `.` is a relative import — "the `cli` next to me in this package"), then run it as the process exit code. Now `python -m ccwc` works — even in a fresh checkout where you never installed the console script. (This repo's `ccwc` doesn't ship a `__main__.py` yet; adding exactly these two lines is what would make `python -m ccwc` light up. Writing that file is your k7b kata.)

> **Quick check:** `python -m ccwc` and `python src/ccwc/cli.py` both aim to run your tool. Which one is safe from the "a local file named `queue.py` shadows the stdlib" trap, and why? <details><summary>Answer</summary>`python -m ccwc`. Running a file path prepends *that file's directory* to the front of `sys.path`, so a stray `queue.py` beside it would shadow the standard library's `queue`. `-m` resolves by import path and doesn't prepend the script's directory the same way.</details>

**Why `raise SystemExit(main())` and not `main()`?** Because — just like the generated shim's `sys.exit(main())` — this makes `main()`'s **return value the process exit code**. `raise SystemExit(x)` and `sys.exit(x)` are the same mechanism: if `x` is an int, that's the exit status; if it's `None`, the status is `0`. This is the through-line from Phase 1 and Phase 4: a well-behaved `main()` **returns an int** (0 = success, non-zero = failure), and both entry points forward that number to the shell so `ccwc file && echo ok` branches correctly. A `main()` that returns `None` exits `0` — fine for the happy path, but you lose the ability to signal failure.

## 7.4 Three entries, one function — and when you get each free

You now have three ways to reach the same `main()`. They differ entirely in **what they require of the user** and **what you get for free**.

![Three doors into ccwc — the installed console script, python -m ccwc via __main__.py, and python src/ccwc/cli.py by file path — all converge on the same main(); each edge is annotated with what that route requires.](assets/figures/fig-7-three-entries.png)

| Route | Needs installing? | On `PATH`? | cwd-sensitive? | You get it free when… | Main risk |
|-------|-------------------|-----------|----------------|------------------------|-----------|
| `ccwc` (console script) | **Yes** (`uv sync`/`pip install`) | Yes — it's a generated file in `bin/` | No | you declared `[project.scripts]` and installed | nothing to run until installed |
| `python -m ccwc` | No (just importable) | No | No — resolves by `sys.path` | you add a `__main__.py` | needs the package importable |
| `python src/ccwc/cli.py` | No | No | **Yes** — path + cwd matter | always (any `.py` file) | prepends script dir → can shadow stdlib |

The short version: the **console script** is the polished front door for end users (`ccwc file.txt` — looks like any Unix tool), but costs an install. **`python -m`** is the developer's and CI's friend — it always targets the current environment and needs no `PATH` juggling. **`python file.py`** is the zero-ceremony way to run a loose script, but it's the most fragile: wrong directory and it can't find its own package, or it silently shadows a stdlib module.

> **Quick check:** You're in CI, you've `uv sync`'d the project but you want to be *certain* you're exercising the installed package (not some stray copy in the checkout dir). Which invocation is safest? <details><summary>Answer</summary>`python -m ccwc`. It resolves `ccwc` via the environment's `sys.path` (the installed package), and doesn't prepend the current directory the way `python somefile.py` does. The console script `ccwc` also works, but `-m` makes "use *this* interpreter's environment" explicit.</details>

## 7.5 Introspecting installed entry points

One more thing worth a mention: entry points aren't just for *your* command — they're how the ecosystem does **plugin discovery**. A tool declares an entry point in a named *group*; other tools list that group at runtime to find plugins. Console scripts live in the group `console_scripts`, and you can list them:

```python
from importlib.metadata import entry_points
eps = entry_points(group="console_scripts")
[e for e in eps if e.name == "ccwc"]
# -> [EntryPoint(name='ccwc', value='ccwc.cli:main', group='console_scripts')]
```

That `value` is your recipe, read back out of the installed metadata — and `EntryPoint` even has a `.load()` method that does the import-then-getattr for you. That's the same machinery pytest, flake8, and friends use to find their plugins. You don't need it for `ccwc`, but now you know the resolution you just learned is the *general* mechanism, not a one-off.

## Exercises

**E7.1 — Read the recipe (reader-solved).** Given `mytool = "pkg.sub.cli:app.run"` in a `[project.scripts]` table, name (a) the module that gets imported, (b) the full attribute path walked on it, and (c) what finally gets called. Then write the two-line `__main__.py` that would make `python -m pkg` do the same thing.

<details><summary>Answer</summary>

- **(a) Module imported:** `pkg.sub.cli` — the entire left of the `:` is one `importlib.import_module("pkg.sub.cli")`.
- **(b) Attribute path:** `app` then `run` — `getattr(module, "app")`, then `getattr(app, "run")`. Two `getattr` calls.
- **(c) Called:** `app.run()` — the bound method, invoked with the return value used as the exit code (`sys.exit(app.run())`).

The equivalent `__main__.py` (living at `pkg/__main__.py`) imports the same callable and runs it as the exit code:

```python
from .sub.cli import app
raise SystemExit(app.run())
```

Note the relative import walks *down* into the subpackage (`.sub.cli`), mirroring the module path. `python -m pkg` runs `pkg/__main__.py`; `python -m pkg.sub.cli` would instead need a `cli` module that runs itself under `if __name__ == "__main__":`.
</details>

**E7.2 — Resolve the real `ccwc` yourself (hands-on).** In this repo, prove the recipe resolves to the real function. From the repo root, after `uv sync`:

```bash
uv run python -c "import importlib; m = importlib.import_module('ccwc.cli'); print(getattr(m, 'main'))"
```

You should see `<function main at 0x…>` — that's the actual `main` defined in `challenges/01-wc/src/ccwc/cli.py`, reached by exactly the import-then-getattr the generated shim performs. Bonus: run `cat .venv/bin/ccwc`. You'll see about ten lines — ignore the `if sys.argv[0].endswith(".exe")` block in the middle (Windows boilerplate that's inert on macOS/Linux) and find the two that are the whole point: `from ccwc.cli import main` and `sys.exit(main())`, the recipe turned into code.

**Practice:** now do [`practice/k7a-resolveentry`](practice/k7a-resolveentry/) (build the resolver the packaging machinery uses) and [`practice/k7b-dashm`](practice/k7b-dashm/) (author a `__main__.py`), then the challenge [`practice/c7-entryshim`](practice/c7-entryshim/) (reproduce, in pure Python, what pip/hatch generate — resolve *and* run). See the PRACTICE MAP in the [roadmap](roadmap.md).

> **Gate 7** — all `practice/k7*` and `practice/c7*` judges green + self-checks ticked before Phase 8. You should be able to state, without notes, what `ccwc = "ccwc.cli:main"` resolves to and write a `__main__.py` from memory.

**Next:** [`08-uv-workspaces.md`](08-uv-workspaces.md) — now that you know what the recipe resolves to, wire the package into a `uv` workspace as a member and `uv run` its command.
