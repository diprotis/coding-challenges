---
name: new-challenge
description: Scaffold a new codingchallenges.fyi challenge into this repo. Use when the operator pastes a challenge URL or challenge markdown and wants to start it. Creates the challenges/NN-slug/ workspace member with stubs, real fixture data, and a journal — zero implementation code.
---

# Scaffold a new challenge

Input: a codingchallenges.fyi URL, or pasted challenge markdown. Output: a committed,
`uv sync`-clean workspace member the operator can start implementing in.

## Hard rule

The scaffold contains **zero implementation logic**. The CLI stub raises
`NotImplementedError`. You do not write solution code now or later (see /CLAUDE.md).

## Steps

1. **Derive the folder name** `challenges/NN-slug/`:
   - `NN` = next number after the highest existing `challenges/` entry (zero-padded).
   - `slug` = short tool name from the challenge (e.g. `wc`, `json-parser`, `grep`).
   - Package name = slug with `-` → `_`, prefixed `cc` if it would shadow a real
     tool/module (e.g. `ccwc`). Console script name = what the challenge page uses
     (codingchallenges.fyi typically names it `cc<tool>`).

2. **Capture the statement** into `challenge.md`:
   - URL given → WebFetch the page; markdown given → use it verbatim.
   - Must faithfully preserve: the goal, every step, every expected command/output pair
     (exact numbers), and any fixture download links. Add a `Source:` line with the URL
     and fetch date. These numbers become test expectations later — do not paraphrase them.

3. **Scaffold the member** (create all of these):
   - `pyproject.toml`: package name, `requires-python = ">=3.12"`, console script →
     `<pkg>.cli:main`, hatchling build backend.
   - `src/<pkg>/__init__.py` (empty) and `src/<pkg>/cli.py`:
     ```python
     def main() -> None:
         raise NotImplementedError("implemented by the operator — see challenge.md")
     ```
   - `tests/__init__.py` absent (pytest rootdir handles it); create `tests/fixtures/`.
   - `README.md` journal: challenge title + link, a `- [ ]` checkbox per challenge step,
     empty `## Notes` and `## Learnings` sections.

4. **Fetch real fixture data**: download every fixture the challenge page links
   (Dropbox links need `dl=1`) into `tests/fixtures/`. Verify it's real: check size /
   first line against what the challenge implies. If a download is blocked
   (auth/captcha/dead link), STOP and ask the operator — never substitute generated data.

5. **Register the member** in root `pyproject.toml`: add the package to `[project]
   dependencies` and `[tool.uv.sources] <pkg> = { workspace = true }`. (The workspace
   glob already covers `challenges/*`.)

6. **Write ONE smoke test** `tests/test_fixture.py` asserting a real, checkable property
   of the downloaded fixture taken from the challenge page (e.g. byte size == the
   published `-c` count). This proves the fixture is genuine. Do NOT write the full
   suite — that's the operator-initiated `/tdd` step.

7. **Verify**: `uv sync` succeeds, `uv run pytest challenges/NN-slug` passes,
   `uv run <script>` raises `NotImplementedError` (proves the entry point is wired).

8. **Update the README index** table (status 🚧 In progress) and **commit**:
   `feat(NN-slug): scaffold <challenge name>`.

Then tell the operator: scaffold done, suggested `/chapter` topic for the theory, and
that `/tdd` is the next step when they're ready to code.
