# k9a — zipapp (module `mkpyz`, function `make_pyz`)

**Difficulty:** Medium · **Concepts:** zipapps, `zipapp.create_archive`, single-file distribution · **Phase:** [09 — Shipping executables](../../09-executables.md)

## The scenario

Your team's CLI, `taskcli`, is pure-Python and needs to run on a fleet of build
boxes that all have a `python3` but where nobody wants to `pip install` anything.
The clean answer is a **zipapp**: bundle the package into a single `.pyz` file,
drop it on each box, and run it with `python taskcli.pyz`. You're wiring this into
CI, so it has to be a **function**, not a shell one-liner — `make_pyz` takes a
package directory and an entry spec and produces the distributable artifact.

## The tool

This is the programmatic form of `python -m zipapp src/pkg -m "cli:main" -o out.pyz`.
Under the hood that CLI just calls [`zipapp.create_archive`](https://docs.python.org/3/library/zipapp.html#zipapp.create_archive)
from the standard library — the same function you'll call here. A `.pyz` is a ZIP
of your code with a `__main__.py` at its root that Python knows how to execute
directly; `zipapp` *generates* that `__main__.py` for you from the `main` spec.

> Note the module is named `mkpyz.py`, not `zipapp.py`. If you named your file
> `zipapp.py` it would **shadow** the stdlib `zipapp` module you need to import,
> and `import zipapp` would find your own empty file instead. Naming tools after
> what they *do* (`mkpyz`) avoids clobbering the library they lean on.

## Signature

```python
def make_pyz(source_dir: str, main: str, target: str) -> str:
    """Bundle SOURCE_DIR into an executable zipapp at TARGET; return TARGET."""
```

- `source_dir` — path to the directory whose contents become the archive.
- `main` — a `"module:function"` entry spec **relative to the archive root**
  (e.g. `"cli:main"` when `cli.py` sits at the top of `source_dir`).
- `target` — path to write the `.pyz` to.
- returns `target`.

## Examples

Given a `source_dir` containing a `cli.py` with `def main(): print("hi")`:

```python
make_pyz(source_dir, "cli:main", "/tmp/tool.pyz")
# -> "/tmp/tool.pyz"
#    and /tmp/tool.pyz now exists, is a valid zip, and contains __main__.py
```

Running the result executes the entry function:

```console
$ python /tmp/tool.pyz
hi
```

## Constraints

- Use the standard-library `zipapp` module. Do **not** hand-roll a zip with
  `zipfile` — the point is that `zipapp` writes the `__main__.py` for you.
- Return the `target` path (so a caller can chain on it).
- Standard library only. Don't shell out to `python -m zipapp`; call the API.

## Hints

<details><summary>Hint 1 — which function, which arguments</summary>

The whole job is one call to `zipapp.create_archive(...)`. Look at its signature:
it takes the source, and keyword arguments `target=` and `main=`. You already have
all three values as parameters — pass them straight through.
</details>

<details><summary>Hint 2 — what it produces, and what to return</summary>

`create_archive` returns `None`; it writes the file as a side effect. So call it,
then `return target` yourself. After the call, `target` exists on disk, is a valid
zip (`zipfile.is_zipfile(target)` is `True`), and contains a `__main__.py` that
`zipapp` generated from your `main` spec — you never write that file by hand.
</details>

## Run the judge

```bash
python3 -m pytest k9a-zipapp
```
