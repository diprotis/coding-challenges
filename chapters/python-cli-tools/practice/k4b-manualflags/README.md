# k4b — `manualflags`

**Difficulty:** Medium · **Concepts:** hand-parsing `sys.argv`, "value in next token", the exit-2 usage-error contract · **Phase:** [`04-argv.md`](../../04-argv.md) §4.2–4.3

## The scenario

You're writing a small internal utility and — for now — you're **not allowed `argparse`**
(that's next phase). The tool takes an optional line budget `-n N`, a `-v` verbose switch,
and a list of files to work on. Before you can *do* anything, you have to turn the raw
`sys.argv` list into a clean little settings dict. This is the parsing layer every CLI has;
here you build it by hand so you feel exactly what `argparse` will later do for you.

## The tool

The argument-parsing front end of a typical filter: an option that takes a value
(`-n N`, like `head -n`), a boolean switch (`-v`, like countless tools' `--verbose`), and
positional file arguments. You return the parsed settings; a real tool would then act on
them.

## Signature

```python
def manualflags(argv: list[str]) -> dict:
    ...
```

`argv` is the list **after** the program name (what `sys.argv[1:]` would be). Return:

```python
{"n": int | None, "verbose": bool, "files": [...]}
```

Rules:

- **`-n N`** — the integer value is in the **next** token. Set `"n"` to `int(N)`.
- **`-v`** — a boolean flag (takes no value). Set `"verbose"` to `True`. Default `False`.
- Any other token is a **file** — append it to `"files"` (order preserved).
- Defaults when a flag is absent: `n = None`, `verbose = False`.

**Usage errors — raise `SystemExit(2)`:**

- `-n` with **no following token** (dangling).
- `-n` whose value **is not an integer**.

(Write the error message to `stderr`; the judge only checks the exit code.)

## Examples

| `argv` | result |
|---|---|
| `["-n", "5", "a", "b"]` | `{"n": 5, "verbose": False, "files": ["a", "b"]}` |
| `["-v", "x"]` | `{"n": None, "verbose": True, "files": ["x"]}` |
| `["-n"]` | raises `SystemExit`, code `2` |
| `["-n", "notanumber"]` | raises `SystemExit`, code `2` |

## Constraints

- Standard library only.
- Combined short flags (`-vn`) are **not** required.
- Preserve the order files appear in.

## Hints

<details><summary>Hint 1</summary>
A <code>for tok in argv</code> loop can't "eat the next token" for <code>-n</code>'s
value. Use an index cursor: <code>i = 0; while i &lt; len(argv):</code> and advance
<code>i</code> yourself — by <strong>2</strong> after <code>-n</code>, by <strong>1</strong>
otherwise.
</details>

<details><summary>Hint 2</summary>
Guard the dangling case <em>before</em> you index: if <code>i + 1 &gt;= len(argv)</code>
there is no value, so <code>raise SystemExit(2)</code>. Otherwise wrap
<code>int(argv[i+1])</code> in <code>try/except ValueError</code> and raise
<code>SystemExit(2)</code> there too.
</details>

<details><summary>Hint 3</summary>
<code>raise SystemExit(2)</code> is the same as <code>sys.exit(2)</code>: it sets the
process exit code to 2. Print the human-readable reason to <code>sys.stderr</code> first.
</details>

## Run the judge

```bash
python3 -m pytest k4b-manualflags
```
