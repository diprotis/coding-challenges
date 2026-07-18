# Coding Challenges Workspace — Design

Date: 2026-07-18
Status: Approved (operator answered design Q&A in session)

## Purpose

A public GitHub repo (`diprotis/coding-challenges`) where the operator trains on
[codingchallenges.fyi](https://codingchallenges.fyi) challenges in Python. The operator
writes every line of implementation code. Claude acts as scaffolder, test-writer (via
`/tdd`), study-material generator (via `/chapter`), and Socratic tutor — never as the
implementer.

## Decisions (from design Q&A)

| Decision | Choice |
|---|---|
| Location | `/Volumes/workplace/coding-challenges` |
| Remote | Public GitHub repo via `gh`, pushed immediately |
| Python tooling | uv workspace: one root `pyproject.toml`, each challenge a workspace member sharing one venv and one `pytest` run |
| Tutor behavior | Socratic, never writes solution code; guiding questions → concepts → at most narrow pseudocode. Tests are the one exception (`/tdd`) |
| Machinery | Approach B: read-only `tutor` agent + `/new-challenge` scaffold skill + CLAUDE.md rules (no blocking hooks) |
| Git identity | Keep global `diprotis@amazon.com` (operator explicitly accepted public exposure) |

## Layout

```
coding-challenges/
├── README.md                  # public-facing: index, setup, training method
├── CLAUDE.md                  # agent rules: tutor-not-implementer, workflow, commands
├── LICENSE                    # MIT
├── .gitignore
├── pyproject.toml             # uv workspace root; members = challenges/*
├── uv.lock                    # committed
├── .claude/
│   ├── agents/tutor.md        # Socratic tutor; tools: Read, Glob, Grep, WebFetch only
│   └── skills/new-challenge/SKILL.md   # deterministic scaffold procedure
├── docs/superpowers/specs/    # design docs (this file)
├── chapters/                  # /chapter study output, committed
└── challenges/
    └── 01-wc/                 # one folder per challenge, NN = site order
        ├── README.md          # journal: step checklist, notes
        ├── challenge.md       # faithful challenge statement + expected outputs
        ├── pyproject.toml     # workspace member; console script (e.g. ccwc)
        ├── src/ccwc/          # OPERATOR-ONLY territory (stub scaffolded, human-written)
        └── tests/             # /tdd tests + fixtures/ (real downloaded test data)
```

## Components

**Root pyproject** — virtual root (`package = false`), dev group `pytest`. Each challenge
member is added to root `dependencies` with `[tool.uv.sources] <name> = { workspace = true }`
so plain `uv sync` / `uv run` always work with no flags. `/new-challenge` maintains those
two lines.

**`/new-challenge` skill** — input: challenge link or pasted markdown. Steps: derive
`NN-slug` → fetch statement into `challenge.md` → scaffold member (pyproject with console
script, `src/<pkg>/cli.py` stub raising `NotImplementedError`, journal README) → download
real fixtures → write fixture smoke test → register member at root → `uv sync` → run the
smoke test → update README index → commit. Stubs contain zero implementation logic.

**`tutor` agent** — read-only toolset by construction. Response shape: probe with 1–2
questions → explain the concept → check understanding. Refuses full solutions; pseudocode
only for the narrow sub-question asked, never end-to-end.

**CLAUDE.md rules** — prime directive (never write/edit under `challenges/*/src/` beyond
initial stubs; no implementation code in chat either), the 4-step per-challenge workflow
(paste link → `/new-challenge`; `/chapter` to study; `/tdd` for tests; operator runs),
commands, definition of done.

## Per-challenge workflow (operator's 4 steps)

1. Operator pastes challenge link/markdown → Claude runs `/new-challenge`.
2. Operator studies via `/chapter`; concept questions go to the `tutor` agent.
3. `/tdd`: Claude writes failing tests pinned to the challenge's real expected outputs; operator implements until green.
4. Operator runs the tool against the real fixture and cross-checks the site's expected numbers.

## Verification (definition of done for this setup task)

Per global operator rules — real data, no mocks: download the real `test.txt` for
challenge 01, assert its size equals the site's expected `-c` output (342190 bytes),
`uv sync` succeeds, `uv run pytest` passes the smoke test, repo pushed and visible on
GitHub.

## Testing strategy for challenges

Tests pin behavior to the challenge site's published expected outputs against the real
downloaded fixture (e.g. `ccwc -l test.txt == 7145`), plus edge cases (empty input,
stdin). No mocked I/O; tests invoke the real console script or its `main()`.
