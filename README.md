# Coding Challenges

My solutions to [codingchallenges.fyi](https://codingchallenges.fyi) challenges, written in Python — one challenge at a time, test-first, and with every line of implementation written by hand.

## Why this repo exists

This is a deliberate-practice repo. The rule I hold myself to: **AI never writes the implementation.** Claude Code scaffolds the project, generates study material, writes failing tests, and answers questions Socratically — but the code under each challenge's `src/` is mine. See [CLAUDE.md](CLAUDE.md) for the exact rules the agent follows.

## Challenges

| # | Challenge | Status |
|---|-----------|--------|
| 01 | [wc — word count tool](challenges/01-wc/) | 🚧 In progress |

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python ≥ 3.12.

```bash
git clone https://github.com/diprotis/coding-challenges.git
cd coding-challenges
uv sync
```

This is a uv workspace: one shared virtualenv, each challenge is a workspace member with its own console script.

## Running

```bash
# Run all tests, or one challenge's tests
uv run pytest
uv run pytest challenges/01-wc

# Run a challenge's CLI (example: ccwc from challenge 01)
uv run ccwc -c challenges/01-wc/tests/fixtures/test.txt
```

## Repo layout

```
challenges/NN-slug/     one folder per challenge
├── README.md           journal: step checklist, notes, learnings
├── challenge.md        the challenge statement + expected outputs
├── pyproject.toml      workspace member, defines the console script
├── src/<pkg>/          the hand-written implementation
└── tests/              pytest suite + real fixture data
chapters/               study notes generated while learning the theory
docs/                   design docs
```

## How each challenge gets done

1. **Scaffold** — paste the challenge link, the agent creates `challenges/NN-slug/` with stubs and real fixture data (no implementation).
2. **Study** — generate a study chapter on the underlying concepts; ask the tutor agent questions until the theory is clear. The first one, [`chapters/python-cli-tools/`](chapters/python-cli-tools/roadmap.md), covers everything behind challenge 01: stream/file I/O, `argparse`, packaging with `uv`, and shipping executables — 9 phases with a 32-item runnable practice ladder.
3. **TDD** — the agent writes failing tests pinned to the challenge's published expected outputs; I implement until green.
4. **Verify** — run the real tool against the real fixture and cross-check the numbers against the challenge page.

## License

[MIT](LICENSE)
