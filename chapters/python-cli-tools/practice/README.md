# Practice ladder — build the tools, let the judge grade you

This is where the chapter stops being reading and starts being *doing*. Every phase in
[`../roadmap.md`](../roadmap.md) has practice here: **katas** (guided, one concept each),
**challenges** (harder, a scenario with almost no scaffolding), **projects** (combine a
Part's phases), and one **capstone** (the whole chapter in one tool).

None of these implement `wc` — that's your challenge-01 work. They're *adjacent* tools
that drill the exact same muscles.

## The loop

```bash
cd chapters/python-cli-tools/practice

# run one item's judge (it will FAIL — the stub is empty on purpose)
python3 -m pytest k1a-shout

# ...edit k1a-shout/shout.py until...

python3 -m pytest k1a-shout            # GREEN. now read the solution notes.

# run the whole ladder at once
python3 -m pytest
```

If `python3` doesn't have `pytest`, use this repo's virtualenv explicitly:

```bash
/Volumes/workplace/coding-challenges/.venv/bin/python -m pytest k1a-shout
# or, from the repo root:  uv run pytest chapters/python-cli-tools/practice/k1a-shout
```

## How each item is laid out

```
k1a-shout/
├── README.md            the problem: signature, examples, constraints, hints, difficulty
├── shout.py             <- YOU edit this. Ships raising NotImplementedError.
├── test_shout.py        the judge. Don't edit it; make it pass.
└── solution/
    ├── shout.py         a reference implementation that passes the judge
    └── SOLUTION_NOTES.md why it works, and how it maps to real tools
```

- **The module is named after the tool, not `kata.py`.** That's deliberate: it lets
  `python3 -m pytest` (the whole ladder) collect every judge at once without import
  collisions. The judge imports it by that name (`from shout import shout`).
- **The stub fails as shipped.** A judge that passes an empty stub is a broken judge.
- **`solution/` is spoilers.** Open it only after your own judge is green. You learn by
  getting there yourself; the notes then show you the idioms and the real-world tie-in.

## The rules the judges follow (so you can trust them)

- **Deterministic** — fixed seeds, fixed inputs. Same result every run.
- **Offline** — no network, no cloud, no downloads. Everything is local files, in-memory
  streams (`io.StringIO`/`io.BytesIO`), or `tmp_path`.
- **Fast** — each judge runs in well under 10 seconds.
- **Behaviour, not internals** — challenge judges check what your tool *does* (output,
  exit code, files written), not how you structured it. There's usually more than one
  passing design.

## Gates

Each phase ends with a **Gate** in its chapter file: *all that phase's `k*` and `c*`
judges green, and the self-check boxes ticked, before you move on.* The gates are on the
honour system — nothing enforces them but you. They're there because Part B assumes Part
A is in your fingers, not just your notes.

## Index

See the **PRACTICE MAP** table in [`../roadmap.md`](../roadmap.md) for the full ladder
(19 katas · 9 challenges · 3 projects · 1 capstone — 32 runnable items) with difficulty ratings and links.
