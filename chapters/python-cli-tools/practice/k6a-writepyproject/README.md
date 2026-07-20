# k6a — `writepyproject`

**Difficulty:** Easy · **Concepts:** PEP 621 metadata, `[build-system]`, `[project.scripts]`, declarative packaging · **Phase:** [06 — `pyproject.toml` & the `src` layout](../../06-pyproject.md)

## The scenario

You're spinning up `hexpeek` (the hex-dumper from Phase 2) as a brand-new tool and
you want it installable from day one — `pip install .` gives a colleague the `hexpeek`
command on their PATH. Before any code, every modern Python project needs one file:
`pyproject.toml`. Rather than copy-paste and hand-edit it each time, you write a tiny
generator so your project template is always correct.

`build_pyproject` is that generator. Give it a name, version, description, and an entry
target, and it returns a **minimal but valid** `pyproject.toml` as a string — the three
tables every installable tool needs: who the package is, how to build it, and what
command it installs.

## The tool

This echoes what `hatch new`, `uv init`, or `poetry new` scaffold for you: the starter
`pyproject.toml`. You're building the smallest correct version by hand so you understand
every line the scaffolders emit.

## Signature

```python
def build_pyproject(name: str, version: str, description: str, entry: str) -> str:
    """Return a minimal, valid pyproject.toml as a string."""
```

The returned TOML must contain:

- a `[project]` table with `name`, `version`, `description`, and `requires-python = ">=3.12"`;
- a `[build-system]` table whose `requires` includes `"hatchling"` and whose
  `build-backend` is `"hatchling.build"`;
- a `[project.scripts]` table mapping the command `name` to `entry`
  (so `[project.scripts]` has a key equal to `name` with value `entry`).

## Examples

Called as `build_pyproject("hexpeek", "0.1.0", "Hex-dump the first N bytes of a file", "hexpeek.cli:main")`,
the returned string parses (via `tomllib`) to:

```python
data["project"]["name"]              == "hexpeek"
data["project"]["version"]           == "0.1.0"
data["project"]["description"]       == "Hex-dump the first N bytes of a file"
data["project"]["requires-python"]   == ">=3.12"
data["build-system"]["build-backend"] == "hatchling.build"
"hatchling" in data["build-system"]["requires"]
data["project"]["scripts"]["hexpeek"] == "hexpeek.cli:main"
```

And `build_pyproject("shout", "1.2.0", "Uppercase a stream", "shout.cli:main")` parses to
`data["project"]["name"] == "shout"`, `data["project"]["version"] == "1.2.0"`, and
`data["project"]["scripts"]["shout"] == "shout.cli:main"`.

## Constraints

- Return a **string** (the file contents). Do not write to disk.
- The string must be **parseable by `tomllib`** (stdlib in Python 3.11+) — quote string
  values, use `[...]` for the `requires` array.
- `description` will not contain a double-quote character, so a simple string template is
  enough — you do not need to implement TOML escaping.
- Standard library only. (You don't even need to `import` anything to build the string.)

## Hints

<details><summary>Hint 1 — it's just a formatted string</summary>

You are producing text, not a data structure. An f-string (or `str.format`) with the
four values interpolated into a fixed TOML template is the whole job. Look at the real
[`challenges/01-wc/pyproject.toml`](../../../../challenges/01-wc/pyproject.toml) for the
exact shape to mirror.
</details>

<details><summary>Hint 2 — the three tables and their quoting</summary>

TOML string values go in double quotes; arrays use square brackets:

```toml
[project]
name = "..."            # string → quotes
requires-python = ">=3.12"

[project.scripts]
NAME = "ENTRY"          # the key is the command name; value is the target

[build-system]
requires = ["hatchling"]   # array of strings
build-backend = "hatchling.build"
```

The `[project.scripts]` key must be `name` itself — interpolate it on both the key side
and (as `entry`) the value side.
</details>

## Run the judge

```bash
python3 -m pytest k6a-writepyproject
```
