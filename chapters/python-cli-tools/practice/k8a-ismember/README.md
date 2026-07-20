# k8a — `ismember`

**Difficulty:** Easy · **Concepts:** workspace member discovery, glob-per-segment matching · **Phase:** [08 — uv workspaces](../../08-uv-workspaces.md)

## The scenario

You're writing a tiny linter that sanity-checks a `uv` workspace before CI runs. One
job: given the root's `[tool.uv.workspace] members` globs (in this repo, `["challenges/*"]`),
decide whether a candidate directory would actually be **discovered as a member**. uv's
rule is picky in a way that trips people up: `challenges/*` matches `challenges/01-wc`
but **not** `challenges/01-wc/src` — a single `*` matches exactly **one** path segment,
never a `/`. Your `is_member` reproduces that discovery test so the linter can flag a
`pyproject.toml` that's sitting in a directory the glob will never reach.

## The tool

This echoes the member-discovery step uv does when it reads `[tool.uv.workspace]`: expand
each glob and see whether a directory is in the resulting set. It's the same
one-segment-per-`*` rule shells and `pathlib.PurePath.match` use.

## Signature

```python
def is_member(member_globs: list[str], candidate_relpath: str) -> bool:
    """Return True iff CANDIDATE_RELPATH matches any glob in MEMBER_GLOBS."""
```

`member_globs` are workspace-relative glob strings (e.g. `["challenges/*"]`).
`candidate_relpath` is a workspace-relative POSIX path (e.g. `"challenges/01-wc"`), no
leading slash. A trailing slash on the candidate is insignificant.

## The matching rule (precise)

- Compare **segment by segment**. Split both the glob and the candidate on `/`.
- They match only if they have the **same number of segments** *and* each candidate
  segment matches the corresponding glob segment under shell wildcard rules
  (`fnmatch`: `*` = any run of chars, `?` = one char, `[..]` = a class) — but a wildcard
  **never crosses a `/`**. So `*` matches one whole segment, not part of a path.
- A glob with no wildcards (e.g. `challenges/01-wc`) is just an exact path match.
- Return `True` if **any** glob matches; `False` if the list is empty.

## Examples

| `member_globs` | `candidate_relpath` | result |
|----------------|---------------------|--------|
| `["challenges/*"]` | `"challenges/01-wc"` | `True` |
| `["challenges/*"]` | `"challenges/01-wc/src/ccwc"` | `False` (too deep — `*` is one segment) |
| `["challenges/*"]` | `"other/x"` | `False` |
| `["challenges/*"]` | `"challenges"` | `False` (too shallow) |
| `["pkgs/*", "challenges/*"]` | `"pkgs/taskcli"` | `True` (matches the 2nd glob) |
| `["challenges/01-wc"]` | `"challenges/01-wc"` | `True` (exact-match glob) |
| `[]` | `"challenges/01-wc"` | `False` (no globs) |

## Constraints

- Standard library only. `fnmatch` and/or `pathlib.PurePosixPath` are your friends.
- Pure function: no filesystem access, no printing. It reasons about *paths as strings*,
  not real directories.
- A trailing `/` on the candidate must not change the answer.

## Hints

<details><summary>Hint 1 — why plain <code>fnmatch</code> on the whole path is wrong</summary>

`fnmatch.fnmatch("challenges/01-wc/src", "challenges/*")` returns **`True`**, because
`fnmatch`'s `*` happily eats the `/`. That over-matches. You need `*` to stop at a
segment boundary — so match one segment at a time, not the whole string at once.
</details>

<details><summary>Hint 2 — the segment-count gate</summary>

Split both on `/`. If the two have a different number of segments, it's an immediate
`False` (that alone rejects both the "too deep" and "too shallow" cases). Only when the
counts are equal do you compare segment-by-segment with `fnmatch.fnmatchcase`.
</details>

## Run the judge

```bash
python3 -m pytest k8a-ismember
```
