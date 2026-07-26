# k8b — `wireworkspace`

**Difficulty:** Medium · **Concepts:** `[tool.uv.sources]` wiring, workspace-vs-PyPI resolution, generating TOML · **Phase:** [08 — uv workspaces](../../08-uv-workspaces.md)

## The scenario

Your team's project scaffolder just dropped a new package into a `uv` workspace, but a
directory is only a *discovered* member — nothing installs it until the **root** both
depends on it and knows to resolve it *from the workspace* instead of PyPI. That's a
two-line edit people forget, so you're automating it: emit the root `pyproject.toml`
snippet that wires a distribution as a workspace dependency, exactly the way this repo
wires `ccwc`:

```toml
dependencies = ["ccwc"]
[tool.uv.sources]
ccwc = { workspace = true }
```

`wire_member` produces a full, parseable root snippet with the workspace table, the
dependency, and the source redirect — so the scaffolder can write it straight to disk.

## The tool

This mirrors the root of a `uv` workspace: `[tool.uv.workspace] members`, a `dependencies`
list, and the `[tool.uv.sources]` `{ workspace = true }` redirect. It's the "add this to
your root pyproject" snippet you'd paste when onboarding a member.

## Signature

```python
def wire_member(dist_name: str, existing_members: list[str]) -> str:
    """Return a root-pyproject TOML snippet wiring DIST_NAME as a workspace dep."""
```

## What the returned TOML must contain

Parsed with `tomllib`, the string must satisfy all of:

- `data["tool"]["uv"]["workspace"]["members"]` == `existing_members` **sorted**
  (ascending), preserving every entry.
- `dist_name` appears in `data["project"]["dependencies"]`.
- `data["tool"]["uv"]["sources"][dist_name]` == `{"workspace": True}`.
- `data["tool"]["uv"]["package"]` is `False` (the root is an orchestrator, phase 8.2).

Anything else (the `[project] name`, version) can be whatever you like, as long as it
parses as valid TOML.

## Examples

```python
snippet = wire_member("ccwc", ["challenges/*"])
```

parses to (among other keys):

```toml
[tool.uv.workspace]
members = ["challenges/*"]

[project]
dependencies = ["ccwc"]      # ccwc present

[tool.uv.sources]
ccwc = { workspace = true }  # -> {"workspace": True}
```

And members come out **sorted**:

```python
data = tomllib.loads(wire_member("newpkg", ["pkgs/*", "challenges/*", "apps/*"]))
data["tool"]["uv"]["workspace"]["members"]   # ["apps/*", "challenges/*", "pkgs/*"]
data["tool"]["uv"]["sources"]["newpkg"]      # {"workspace": True}
```

## Constraints

- Return a **string**; do not write files. Standard library only.
- The output must parse cleanly with `tomllib.loads` (Python 3.11+/3.12 stdlib).
- Handle an empty `existing_members` list (emit `members = []`).
- `dist_name` is a normal distribution name (letters, digits, `-`, `_`); a valid TOML
  bare key.

## Hints

<details><summary>Hint 1 — you're building a string, not a data structure</summary>

There's no `tomli-w` in the stdlib, and you don't need it. Build the TOML by hand with
f-strings / `"\n".join(...)`. Then, to be sure it's well-formed, round-trip it once in
your head (or in a REPL) through `tomllib.loads`.
</details>

<details><summary>Hint 2 — a dotted inline table is one line</summary>

`{ workspace = true }` is a TOML **inline table**; `tomllib` reads it back as the dict
`{"workspace": True}`. Sort the members with `sorted(existing_members)` and render each
as a quoted array element.
</details>

## Run the judge

```bash
python3 -m pytest k8b-wireworkspace
```
