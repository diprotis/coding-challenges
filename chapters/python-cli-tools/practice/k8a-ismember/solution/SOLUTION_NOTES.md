# Notes — `ismember`

## The idiom

```python
cand_parts = PurePosixPath(candidate_relpath).parts
for glob in member_globs:
    glob_parts = PurePosixPath(glob).parts
    if len(glob_parts) != len(cand_parts):
        continue
    if all(fnmatch.fnmatchcase(seg, pat)
           for seg, pat in zip(cand_parts, glob_parts)):
        return True
return False
```

Two moves: a **segment-count gate**, then **segment-by-segment** `fnmatch`.

## Why not just `fnmatch(candidate, glob)`?

Because `fnmatch`'s `*` **crosses `/`**:

```python
fnmatch.fnmatch("challenges/01-wc/src", "challenges/*")  # -> True  (WRONG for us)
```

That would wrongly call `challenges/01-wc/src` a member. In a workspace (and in shells,
and in `git`'s pathspecs), a single `*` matches **one path segment**. The fix is to never
let a wildcard see a `/`: split on `/` first, then match each piece independently. The
segment-count check does the heavy lifting — it rejects both "too deep"
(`challenges/01-wc/src`, 3 vs 2) and "too shallow" (`challenges`, 1 vs 2) before any
wildcard logic runs.

## Two small but load-bearing choices

- **`PurePosixPath(...).parts`** splits on `/` and quietly drops a trailing slash, so
  `"challenges/01-wc/"` and `"challenges/01-wc"` produce the same tuple — that's the
  trailing-slash edge handled for free.
- **`fnmatchcase`, not `fnmatch`.** Plain `fnmatch` normalises case using the host OS's
  rules (case-insensitive on macOS/Windows), which would make the judge non-deterministic
  across machines. `fnmatchcase` is always case-sensitive.

## How it maps to a real tool

This is exactly the discovery step uv performs when it reads
`[tool.uv.workspace] members = ["challenges/*"]`: it expands each glob against the repo
and the matching directories (that contain a `pyproject.toml`) become members.
`pathlib.PurePath.match` implements the same one-segment-per-`*` semantics — you could
build this on `PurePosixPath(candidate).match(glob)` too, but note `match` anchors from
the **right**, so `a/challenges/01-wc` would spuriously match `challenges/*`; the explicit
segment-count-plus-`fnmatchcase` version avoids that surprise and mirrors uv's
root-relative matching precisely.
