# Notes — `writepyproject`

## The idiom

The output is *text*, so the tool is a single f-string with four holes:

```python
return f'''[project]
name = "{name}"
version = "{version}"
description = "{description}"
requires-python = ">=3.12"
dependencies = []

[project.scripts]
{name} = "{entry}"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
'''
```

No `import` needed to *build* the string. The judge parses it back with `tomllib`
(stdlib since Python 3.11) to prove the shape is well-formed and the values landed in
the right tables. Generating a config and round-tripping it through the real parser is
exactly how config-scaffolding tools test themselves.

## Why these three tables

- **`[project]`** is the PEP 621 metadata table: `name`, `version`, `description`,
  `requires-python`. This is *who* the package is — the same fields PyPI shows and pip
  reads. `dependencies = []` is optional here but makes the "no third-party deps" fact
  explicit, matching the real `ccwc`.
- **`[build-system]`** names the *build backend* — the tool that turns your source into a
  wheel. `requires = ["hatchling"]` tells the installer what to fetch to run the build;
  `build-backend = "hatchling.build"` is the import path the installer calls. Every
  installable project needs this table (PEP 518); without it, tools fall back to a
  legacy setuptools shim.
- **`[project.scripts]`** declares the console command. The key is the command name a
  user types; the value is a `"pkg.module:func"` target. Deep-dived in Phase 7.

## The key-equals-name trick

`{name} = "{entry}"` interpolates `name` on **both** sides: it is the command name (the
bare key) *and* it seeds the value's package path via `entry`. That's why calling with
`name="shout"` yields `[project.scripts] shout = "shout.cli:main"`. TOML bare keys allow
letters, digits, `-`, and `_`, so hyphenated names like `my-tool` work too.

## How it maps to a real tool

This is the file `uv init`, `hatch new`, and `poetry new` write for you on day one. By
building the minimal version by hand, you can read (and fix) anything a scaffolder emits
— and you've mirrored the exact shape of the real `challenges/01-wc/pyproject.toml` in
this repo.
