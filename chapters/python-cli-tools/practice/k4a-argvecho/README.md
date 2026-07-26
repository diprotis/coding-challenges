# k4a — `argvecho`

**Difficulty:** Easy · **Concepts:** `sys.argv`, options vs positionals, `--` marker, bare `-` · **Phase:** [`04-argv.md`](../../04-argv.md) §4.1–4.2

## The scenario

A teammate swears the shell is "eating" one of their arguments, and you're both tired of
guessing. You want a tiny inspection tool — call it `argvecho` — that takes whatever the
shell handed the program and reports, unambiguously, which tokens it treated as **options**
and which as **positionals**. It's the argument-parsing cousin of running `echo "$@"`: a
no-logic mirror you point at a confusing invocation to see what actually arrived.

## The tool

Echoes back the *classification* of a raw argument list — the same first move every
argument parser makes before it does anything useful. Think of it as the debug view of
`argparse`'s intake step.

## Signature

```python
def parse_argv(argv: list[str]) -> dict:
    ...
```

`argv` is the list **after** the program name — i.e. what `sys.argv[1:]` would be. Return:

```python
{"options": [...], "positionals": [...]}
```

Classification rules:

- A token that **starts with `-`** is an **option** — kept verbatim (`-a`, `--lines=5`).
- **Exception — the bare `-`** is a **positional** (the "read from stdin" convention).
- A **`--`** token is the **end-of-options marker**: it is *dropped*, and every token
  after it is a **positional**, even if it starts with `-`.
- Everything else is a **positional**.

## Examples

| `argv` | `options` | `positionals` |
|---|---|---|
| `["-a", "x", "-b"]` | `["-a", "-b"]` | `["x"]` |
| `["--", "-x"]` | `[]` | `["-x"]` |
| `[]` | `[]` | `[]` |
| `["-"]` | `[]` | `["-"]` |
| `["-a", "--", "-b", "-"]` | `["-a"]` | `["-b", "-"]` |

## Constraints

- Preserve input order within each list.
- The `--` marker is consumed, never emitted.
- Standard library only. One pass over `argv` is plenty.

## Hints

<details><summary>Hint 1</summary>
Walk the list once. Keep a boolean like <code>end_of_options</code> that starts
<code>False</code> and flips <code>True</code> the moment you see a <code>"--"</code>.
</details>

<details><summary>Hint 2</summary>
Order your checks carefully. Test for <code>"--"</code> and for the bare <code>"-"</code>
<em>before</em> the general <code>tok.startswith("-")</code> test — otherwise those two
special tokens fall into the wrong bucket.
</details>

<details><summary>Hint 3</summary>
Once <code>end_of_options</code> is <code>True</code>, stop classifying — append every
remaining token straight to <code>positionals</code>.
</details>

## Run the judge

```bash
python3 -m pytest k4a-argvecho
```
